# Copyright 2026 Serichai
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import json
import logging
from unittest.mock import patch

import requests

from odoo.exceptions import UserError
from odoo.tests import tagged

from .common import AiConnectorCase

LOGGER = "odoo.addons.serichai_ai_connector"
SLEEP = "odoo.addons.serichai_ai_connector.clients.base.time.sleep"


@tagged("post_install", "-at_install")
class TestProviderErrors(AiConnectorCase):
    def _kinds(self):
        """``(connection, successful response builder)`` for both kinds."""
        return (
            (self.connection_openai, self.openai_text),
            (self.connection_anthropic, self.anthropic_text),
        )

    @staticmethod
    def _key(conn):
        return conn.sudo().api_key

    # TC-050: refused key -> "not authorised", no retry (401 and 403)
    # (401 already mapped by T010/TC-010; 403 and the no-retry check are new)
    def test_tc050_refused_key(self):
        for conn, _ok in self._kinds():
            for status in (401, 403):
                with self.subTest(kind=conn.kind, status=status):
                    with patch(SLEEP) as sleep, \
                            self.mock_http(self.http_error(status)) as calls, \
                            self.assertRaises(UserError) as error:
                        conn._run("hi")
                    message = str(error.exception)
                    self.assertIn("not authorised", message)
                    self.assertIn("Contact an administrator", message)
                    self.assertIn(conn.name, message)
                    self.assertEqual(len(calls), 1)
                    sleep.assert_not_called()

    # TC-051: busy once, retried after retry-after, then answered
    def test_tc051_busy_then_ok(self):
        for conn, ok in self._kinds():
            with self.subTest(kind=conn.kind):
                with patch(SLEEP) as sleep, \
                        self.mock_http(
                            self.http_error(529, headers={"retry-after": "2"}), ok("hi")
                        ) as calls:
                    answer, *_ = conn._run("hello")
                self.assertEqual(answer, "hi")
                self.assertEqual(len(calls), 2)
                sleep.assert_called_once_with(2.0)

    # TC-052: busy twice -> "busy", exactly 2 calls
    def test_tc052_busy_twice(self):
        for conn, _ok in self._kinds():
            with self.subTest(kind=conn.kind):
                with patch(SLEEP) as sleep, \
                        self.mock_http(
                            self.http_error(503), self.http_error(503)
                        ) as calls, \
                        self.assertRaises(UserError) as error:
                    conn._run("hi")
                self.assertIn("busy", str(error.exception))
                self.assertEqual(len(calls), 2)
                self.assertEqual(sleep.call_count, 1)

    # TC-053: timeout -> "within 15 seconds", sent with timeout=15, 1 call
    def test_tc053_timeout(self):
        for conn, _ok in self._kinds():
            conn.timeout = 15
            with self.subTest(kind=conn.kind):
                with patch(SLEEP) as sleep, \
                        self.assertLogs(LOGGER, "WARNING") as logs, \
                        self.mock_http(requests.Timeout("read timed out")) as calls, \
                        self.assertRaises(UserError) as error:
                    conn._run("hi")
                self.assertIn("within 15 seconds", str(error.exception))
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0].timeout, 15)
                sleep.assert_not_called()
                self.assertIn("no answer within 15s", logs.output[0])

    # TC-054: the key never appears in an exception message or a log record
    def test_tc054_key_never_leaks(self):
        for conn, _ok in self._kinds():
            key = self._key(conn)
            cases = {
                "rejected": [
                    self.http_error(
                        400, {"error": {"message": f"Invalid key {key} in request"}}
                    )
                ],
                "unauthorised": [self.http_error(401, f"bad key {key}")],
                "forbidden": [self.http_error(403, f"bad key {key}")],
                "busy": [
                    self.http_error(529, f"overloaded {key}"),
                    self.http_error(529, f"overloaded {key}"),
                ],
                "timeout": [requests.Timeout(f"timed out, key={key}")],
                "unreachable": [requests.ConnectionError(f"refused, key={key}")],
                "unexpected": [
                    self._response(
                        200, f"<html>{key}</html>", {"Content-Type": "text/html"}
                    )
                ],
            }
            for case, items in cases.items():
                with self.subTest(kind=conn.kind, case=case), patch(SLEEP):
                    with self.assertLogs(LOGGER, "DEBUG") as logs, \
                            self.mock_http(*items), \
                            self.assertRaises(UserError) as error:
                        logging.getLogger(LOGGER).debug("TC-054 start")
                        conn._run("hi")
                    message = str(error.exception)
                    self.assertNotIn(key, message)
                    for line in logs.output:
                        self.assertNotIn(key, line)
                    if case == "rejected":
                        # the provider's detail is shown, scrubbed
                        self.assertIn("rejected", message)
                        self.assertIn("Invalid key *** in request", message)
                        self.assertTrue(any("***" in line for line in logs.output))
                    if case in ("timeout", "unreachable"):
                        # the error text is logged, scrubbed
                        self.assertTrue(
                            any("key=***" in line for line in logs.output)
                        )

    # TC-055: unreadable reply -> "unexpected answer"; no record changed
    # (missing choices/content was already mapped by T010; the non-JSON
    # reply is new)
    def test_tc055_unexpected_answer(self):
        tools = self.env.ref("serichai_ai_connector.post_message")
        for conn, _ok in self._kinds():
            for case, response in (
                (
                    "html",
                    self._response(
                        200, "<html>Gateway</html>", {"Content-Type": "text/html"}
                    ),
                ),
                ("json without answer", self._response(200, {"id": "x"})),
            ):
                messages_before = self.partner.message_ids
                write_date = self.partner.write_date
                with self.subTest(kind=conn.kind, case=case):
                    with patch(SLEEP), \
                            self.mock_http(response) as calls, \
                            self.assertRaises(UserError) as error:
                        conn._run("hi", tools=tools, record=self.partner)
                    self.assertIn("unexpected answer", str(error.exception))
                    self.assertEqual(len(calls), 1)
                    self.partner.invalidate_recordset()
                    self.assertEqual(self.partner.message_ids, messages_before)
                    self.assertEqual(self.partner.write_date, write_date)

    # TC-056: unreachable -> "could not be reached"
    def test_tc056_unreachable(self):
        for conn, _ok in self._kinds():
            with self.subTest(kind=conn.kind):
                with patch(SLEEP) as sleep, \
                        self.assertLogs(LOGGER, "WARNING") as logs, \
                        self.mock_http(requests.ConnectionError("refused")) as calls, \
                        self.assertRaises(UserError) as error:
                    conn._run("hi")
                self.assertIn("could not be reached", str(error.exception))
                self.assertEqual(len(calls), 1)
                sleep.assert_not_called()
                self.assertIn("unreachable: refused", logs.output[0])

    # TC-057: retry wait bounds: 1 s without header, capped at the timeout
    def test_tc057_retry_wait_bounds(self):
        for conn, ok in self._kinds():
            conn.timeout = 60
            for headers, expected in (
                ({}, 1),
                ({"retry-after": "999"}, 60),
                # not in the TC: an HTTP-date (non-numeric) value waits 1 s
                ({"retry-after": "Wed, 21 Oct 2026 07:28:00 GMT"}, 1),
            ):
                with self.subTest(kind=conn.kind, headers=headers):
                    with patch(SLEEP) as sleep, \
                            self.mock_http(
                                self.http_error(429, headers=headers), ok("hi")
                            ) as calls:
                        answer, *_ = conn._run("hi")
                    self.assertEqual(answer, "hi")
                    self.assertEqual(len(calls), 2)
                    sleep.assert_called_once_with(expected)

    # Not in a TC: a 4xx other than 401/403/429 is not retried and gives the
    # plain "rejected" message (contract #rejected).
    def test_rejected_not_retried(self):
        for conn, _ok in self._kinds():
            with self.subTest(kind=conn.kind):
                with patch(SLEEP) as sleep, \
                        self.assertLogs(LOGGER, "WARNING") as logs, \
                        self.mock_http(
                            self.http_error(
                                404, {"error": {"message": "No such model"}}
                            )
                        ) as calls, \
                        self.assertRaises(UserError) as error:
                    conn._run("hi")
                self.assertEqual(
                    str(error.exception),
                    "The AI service rejected the request: No such model",
                )
                self.assertEqual(len(calls), 1)
                sleep.assert_not_called()
                self.assertIn("HTTP 404", logs.output[0])

    # Review CR4: any other requests error (e.g. too many redirects, invalid
    # URL) is a plain "could not be reached", logged without the key
    def test_review_cr4_other_request_errors(self):
        for conn, _ok in self._kinds():
            key = self._key(conn)
            for error in (
                requests.TooManyRedirects(f"loop key={key}"),
                requests.exceptions.InvalidURL(f"bad url key={key}"),
                requests.RequestException(f"other key={key}"),
            ):
                with self.subTest(kind=conn.kind, error=type(error).__name__):
                    with patch(SLEEP) as sleep, \
                            self.assertLogs(LOGGER, "WARNING") as logs, \
                            self.mock_http(error) as calls, \
                            self.assertRaises(UserError) as caught:
                        conn._run("hi")
                    self.assertIn("could not be reached", str(caught.exception))
                    self.assertNotIn(key, str(caught.exception))
                    self.assertEqual(len(calls), 1)
                    sleep.assert_not_called()
                    self.assertTrue(any("key=***" in line for line in logs.output))
                    for line in logs.output:
                        self.assertNotIn(key, line)

    # Review CR8 / QE3: malformed 200 answers (message null or a string,
    # usage not an object) give "unexpected answer", not a raw error
    def test_review_cr8_qe3_malformed_answers(self):
        openai = self.openai_text("hi").json()
        anthropic = self.anthropic_text("hi").json()
        cases = []
        for case, message in (("message null", None), ("message string", "hi")):
            body = json.loads(json.dumps(openai))
            body["choices"][0]["message"] = message
            cases.append((self.connection_openai, case, body))
        body = json.loads(json.dumps(openai))
        body["usage"] = "lots"
        cases.append((self.connection_openai, "usage string", body))
        body = json.loads(json.dumps(anthropic))
        body["usage"] = "lots"
        cases.append((self.connection_anthropic, "usage string", body))
        body = json.loads(json.dumps(anthropic))
        body["content"] = ["text"]
        cases.append((self.connection_anthropic, "block string", body))
        for conn, case, body in cases:
            with self.subTest(kind=conn.kind, case=case):
                with patch(SLEEP), \
                        self.mock_http(self._response(200, body)) as calls, \
                        self.assertRaises(UserError) as error:
                    conn._run("hi")
                self.assertIn("unexpected answer", str(error.exception))
                self.assertEqual(len(calls), 1)

    # Review QE2: the key is scrubbed before the provider text is cut, so a
    # key crossing the cut point never leaks in part (NFR-001)
    def test_review_qe2_scrub_before_truncate(self):
        for conn, _ok in self._kinds():
            key = self._key(conn)
            part = key[:6]
            for case, response in (
                # message: error.message cut at 500
                (
                    "json detail",
                    self.http_error(400, {"error": {"message": "x" * 494 + key}}),
                ),
                # log line: raw body cut at 500
                ("raw body log", self.http_error(400, "x" * 494 + key)),
                # message: raw body cut at 200
                ("raw body detail", self.http_error(400, "x" * 194 + key)),
            ):
                with self.subTest(kind=conn.kind, case=case):
                    with patch(SLEEP), \
                            self.assertLogs(LOGGER, "WARNING") as logs, \
                            self.mock_http(response), \
                            self.assertRaises(UserError) as error:
                        conn._run("hi")
                    self.assertIn("rejected", str(error.exception))
                    self.assertNotIn(part, str(error.exception))
                    for line in logs.output:
                        self.assertNotIn(part, line)

    # Review QE5: redirects are not followed (the key is never forwarded to
    # another host); a 3xx answer is a plain error, not retried
    def test_review_qe5_redirect_refused(self):
        for conn, _ok in self._kinds():
            for status in (301, 302, 307, 308):
                with self.subTest(kind=conn.kind, status=status):
                    with patch(SLEEP) as sleep, \
                            self.assertLogs(LOGGER, "WARNING") as logs, \
                            self.mock_http(
                                self._response(
                                    status, "", {"Location": "https://evil.test/v1"}
                                )
                            ) as calls, \
                            self.assertRaises(UserError) as error:
                        conn._run("hi")
                    self.assertIn("redirect", str(error.exception))
                    self.assertIn(f"HTTP {status}", logs.output[0])
                    self.assertEqual(len(calls), 1)
                    self.assertIs(calls[0].allow_redirects, False)
                    sleep.assert_not_called()
