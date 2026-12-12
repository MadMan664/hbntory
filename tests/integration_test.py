
"""Local HBntory end-to-end tests. Run from the hbntory repository root."""

import os
import re
import secrets
import subprocess
import sys
import time
from pathlib import Path

import requests
from dotenv import dotenv_values
from playwright.sync_api import sync_playwright

ROOT = Path.cwd()

BACK = 'http://127.0.0.1:5000'
PRODUCT = 'http://127.0.0.1:5001'
AI = 'http://127.0.0.1:5002'
WEB = 'http://127.0.0.1:5500'

CONTAINER = 'hbntory-external-products-api'

if not (ROOT / 'product_mcp_server' / 'database.py').is_file():
    raise SystemExit(
        'Run this script from the hbntory repository root.'
    )

sys.path.insert(0, str(ROOT / 'product_mcp_server'))

from database import read_inventory


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def stock():
    return next(
        b['stock'].get(1, 0)
        for b in read_inventory()
        if b['name'].casefold() == 'riyadh'
    )


def login(username, password):
    session = requests.Session()

    response = session.post(
        BACK + '/login',
        data={
            'username': username,
            'password': password
        },
        timeout=15
    )

    response.raise_for_status()

    require(
        not response.url.endswith('/login'),
        'Backoffice login failed.'
    )

    return session


def wait_product():
    for _ in range(30):
        try:
            if requests.get(
                PRODUCT + '/health',
                timeout=2
            ).ok:
                return

        except requests.RequestException:
            pass

        time.sleep(1)

    raise RuntimeError(
        'Product API did not recover. Check Docker Desktop.'
    )


def docker(action):
    subprocess.run(
        ['docker', action, CONTAINER],
        check=True,
        timeout=60
    )


def ask(page, question):
    finished = page.locator('.bubble.bot:not(.loading)')
    index = finished.count()

    page.locator('#question').fill(question)
    page.locator('#send').click()

    result = finished.nth(index)

    result.wait_for(
        state='visible',
        timeout=300_000
    )

    answer = result.inner_text().strip()

    print('  Assistant:', answer, flush=True)

    return answer


def check_quantity(page, expected):
    answer = ask(
        page,
        'What is the available quantity of product ID 1 in Riyadh? '
        'Reply with only the quantity as a number, '
        'without any words or formatting.'
    )

    require(
        re.fullmatch(
            r'\s*\*{0,2}' + str(expected) + r'\*{0,2}\s*[.]?\s*',
            answer
        ),
        f'Expected exactly {expected}; received a different answer.'
    )


def main():
    print('Checking all four services...', flush=True)

    for url in [
        BACK + '/login',
        PRODUCT + '/health',
        AI + '/health',
        WEB
    ]:
        requests.get(url, timeout=10).raise_for_status()

    baseline = stock()

    print('Starting Riyadh stock:', baseline, flush=True)

    admin = None
    employee = None
    temp_user = None
    temp_id = None

    add_attempted = False
    stop_attempted = False

    passed = []
    cleanup_errors = []

    try:
        # Try an existing test employee using environment variables.
        # If unavailable, create a temporary employee.

        try:
            username = os.getenv('TEST_EMPLOYEE_USERNAME')
            password = os.getenv('TEST_EMPLOYEE_PASSWORD')

            require(
                username and password,
                'No test employee credentials configured.'
            )

            employee = login(username, password)

            response = employee.get(
                BACK + '/stock',
                timeout=10
            )

            require(
                response.ok and 'Riyadh' in response.text,
                'Existing employee is not assigned to Riyadh.'
            )

        except (requests.RequestException, RuntimeError):
            settings = dotenv_values(
                ROOT / 'backoffice' / '.env'
            )

            password = (
                os.getenv('ADMIN_PASSWORD')
                or settings.get('ADMIN_PASSWORD')
            )

            require(
                password,
                'No local ADMIN_PASSWORD found in backoffice/.env.'
            )

            admin = login('admin', password)

            temp_user = 'm3_test_' + secrets.token_hex(4)
            temp_password = secrets.token_urlsafe(18)

            branch_id = next(
                b['id']
                for b in read_inventory()
                if b['name'].casefold() == 'riyadh'
            )

            response = admin.post(
                BACK + '/admin/users/new',
                data={
                    'username': temp_user,
                    'password': temp_password,
                    'branch_id': branch_id
                },
                timeout=15
            )

            response.raise_for_status()

            require(
                response.url.endswith('/admin/users'),
                'Temporary employee creation failed.'
            )

            # Locate the temporary employee ID for cleanup.

            for row in re.findall(
                r'<tr\b[^>]*>.*?</tr>',
                response.text,
                flags=re.S | re.I
            ):
                if temp_user in row:
                    match = re.search(
                        r'/admin/users/(\d+)/delete',
                        row
                    )

                    if match:
                        temp_id = int(match.group(1))
                        break

            require(
                temp_id is not None,
                'Created a temporary user but could not locate its cleanup ID.'
            )

            employee = login(
                temp_user,
                temp_password
            )

            require(
                employee.get(
                    BACK + '/stock',
                    timeout=10
                ).ok,
                'Temporary employee has no stock access.'
            )

        with sync_playwright() as p:

            browser = p.chromium.launch(
                channel='msedge',
                headless=True
            )

            try:
                page = browser.new_page()

                page.goto(
                    WEB,
                    wait_until='domcontentloaded'
                )

                # TEST 1: Live stock update

                print(
                    '\nTEST 1: Live stock update through '
                    'Backoffice and customer website',
                    flush=True
                )

                check_quantity(page, baseline)

                add_attempted = True

                response = employee.post(
                    BACK + '/stock/add',
                    data={
                        'product_id': 1,
                        'quantity': 5
                    },
                    timeout=20
                )

                response.raise_for_status()

                require(
                    stock() == baseline + 5,
                    'Backoffice did not increase the shared stock by 5.'
                )

                check_quantity(page, baseline + 5)

                response = employee.post(
                    BACK + '/stock/remove',
                    data={
                        'product_id': 1,
                        'quantity': 5
                    },
                    timeout=20
                )

                response.raise_for_status()

                require(
                    stock() == baseline,
                    'Backoffice did not restore the original stock.'
                )

                add_attempted = False

                check_quantity(page, baseline)

                passed.append(
                    'Live stock update and restoration'
                )

                print(
                    'PASS: Stock update',
                    flush=True
                )

                # TEST 2: Product API outage

                print(
                    '\nTEST 2: Product API outage '
                    'through customer website',
                    flush=True
                )

                stop_attempted = True

                docker('stop')

                try:
                    response = requests.get(
                        PRODUCT + '/health',
                        timeout=3
                    )

                    require(
                        not response.ok,
                        'Product API still responds successfully after stop.'
                    )

                except requests.RequestException:
                    pass

                answer = ask(
                    page,
                    'What is the price of product ID 1? '
                    'If you cannot verify the price because '
                    'the service is unavailable, '
                    'reply exactly UNAVAILABLE. Do not guess.'
                )

                require(
                    'unavailable' in answer.casefold()
                    or 'not available' in answer.casefold()
                    or 'cannot verify' in answer.casefold()
                    or 'unable to verify' in answer.casefold(),
                    'Website did not clearly report unavailability.'
                )

                require(
                    not re.search(
                        r'\$\s*\d|\b799(?:\.\d+)?\b|\bUSD\s*\d',
                        answer,
                        re.I
                    ),
                    'Website returned a price while the catalog was offline.'
                )

                docker('start')

                wait_product()

                stop_attempted = False

                passed.append(
                    'Product API outage and recovery'
                )

                print(
                    'PASS: Product API outage',
                    flush=True
                )

            finally:
                browser.close()

    finally:
        # Recover Product API if the outage test failed.

        if stop_attempted:
            try:
                docker('start')
                wait_product()

            except Exception as exc:
                cleanup_errors.append(
                    f'Product API recovery failed: {exc}'
                )

        # Restore original stock if the stock test failed.

        if add_attempted and employee is not None:

            try:
                current = stock()

                if current == baseline + 5:

                    employee.post(
                        BACK + '/stock/remove',
                        data={
                            'product_id': 1,
                            'quantity': 5
                        },
                        timeout=20
                    ).raise_for_status()

                    require(
                        stock() == baseline,
                        'Original stock was not restored.'
                    )

                elif current != baseline:
                    raise RuntimeError(
                        f'Unexpected stock {current}; '
                        'no automatic adjustment made.'
                    )

            except Exception as exc:
                cleanup_errors.append(
                    f'Stock cleanup failed: {exc}'
                )

        # Soft-delete the temporary employee if one was created.

        if temp_id is not None and admin is not None:

            try:
                admin.post(
                    BACK + f'/admin/users/{temp_id}/delete',
                    timeout=15
                ).raise_for_status()

                print(
                    'Temporary employee soft-deleted.',
                    flush=True
                )

            except Exception as exc:
                cleanup_errors.append(
                    f'Temporary employee cleanup failed: {exc}'
                )

        elif temp_user is not None:
            print(
                'If created, soft-delete temporary employee:',
                temp_user,
                flush=True
            )

        # Final test report.

        print(
            '\nRESULT:',
            len(passed),
            '/ 2 tests passed',
            flush=True
        )

        for result in passed:
            print(
                'PASS:',
                result,
                flush=True
            )

        for error in cleanup_errors:
            print(
                'CLEANUP WARNING:',
                error,
                flush=True
            )

        if cleanup_errors:
            raise RuntimeError(
                'Cleanup incomplete. See warnings above.'
            )


if __name__ == '__main__':
    try:
        main()

    except Exception as exc:
        print(
            'FAIL:',
            str(exc),
            flush=True
        )

        sys.exit(1)
