"""Small Python client for the Faraz SMS web service.

Faraz SMS operates its own independent web service.

Documentation: https://docs.farazsms.com
Reference: https://panel.iranpayamak.com/web-service-llms.txt
Official PyPI package: https://pypi.org/project/farazsms/
"""

import requests

# Documented service root. Paths below are appended to it.
DEFAULT_BASE_URL = "https://api.iranpayamak.com"

# Documented default sender line. Override it with a line from the panel.
DEFAULT_LINE_NUMBER = "90008361"


def _local_mobile(number):
    """Return a recipient as 09xxxxxxxxx.

    The web service expects English digits in that form. A leading 98 or +98
    is rewritten so existing lists can be sent without editing every number.
    """
    digits = "".join(ch for ch in str(number) if ch.isdigit())
    if digits.startswith("0098"):
        digits = digits[4:]
    if digits.startswith("98") and len(digits) > 10:
        digits = "0" + digits[2:]
    if len(digits) == 10 and digits.startswith("9"):
        digits = "0" + digits
    return digits


def _recipient_list(number):
    if isinstance(number, str):
        values = [number]
    else:
        values = list(number)
    return [_local_mobile(value) for value in values]


class FarazSms:
    """Client for simple send, pattern send, balance, and delivery reports.

    Authentication is the ``Api-Key`` header. Create the key in the panel
    under Web service, then Access keys.
    """

    def __init__(self, api_key, line_number=DEFAULT_LINE_NUMBER, base_url=DEFAULT_BASE_URL):
        self.api_key = api_key
        self.line_number = line_number
        self.base_url = base_url.rstrip("/")
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Api-Key": self.api_key,
        }

    def _make_request(self, method, endpoint, payload=None, params=None):
        """Call one documented path and return the JSON body.

        Successful sends answer with HTTP 201. Account and report calls answer
        with HTTP 200. A JSON error envelope is returned as-is so the caller
        can read ``status`` and ``message``.
        """
        url = "{0}/{1}".format(self.base_url, endpoint.lstrip("/"))
        response = requests.request(
            method,
            url,
            headers=self.headers,
            json=payload,
            params=params,
            timeout=30,
        )
        try:
            body = response.json()
        except ValueError:
            body = None

        if 200 <= response.status_code < 300 and body is not None:
            return body
        if isinstance(body, dict):
            return body
        return {"error": "Request failed with status code {0}".format(response.status_code)}

    def send_message(self, number, msg, line_number=None, number_format="english", schedule=None):
        """Send one text to one or more recipients.

        ``POST /ws/v1/sms/simple``

        ``number`` is a list of mobiles, or one mobile string. On success the
        response ``data`` field is the numeric send-request id. Pass that id to
        ``Delivery_check``. Pattern send is the faster option when a template
        already exists in the panel.
        """
        payload = {
            "text": msg,
            "line_number": line_number or self.line_number,
            "recipients": _recipient_list(number),
            "number_format": number_format,
        }
        if schedule is not None:
            payload["schedule"] = schedule
        return self._make_request("POST", "ws/v1/sms/simple", payload=payload)

    def send_pattern(
        self,
        code,
        recipient,
        attributes=None,
        line_number=None,
        number_format="english",
        schedule=None,
    ):
        """Send one approved pattern to a single recipient.

        ``POST /ws/v1/sms/pattern``

        ``code`` is the pattern id from the panel. ``attributes`` maps each
        pattern variable to a string, for example ``{"code": "1234"}``.
        A successful response keeps ``status`` equal to ``success``. It may
        also include an optional ``warnings`` array; that array is omitted
        when there is nothing to report.
        """
        payload = {
            "code": code,
            "recipient": _local_mobile(recipient),
            "attributes": attributes or {},
            "line_number": line_number or self.line_number,
            "number_format": number_format,
        }
        if schedule is not None:
            payload["schedule"] = schedule
        return self._make_request("POST", "ws/v1/sms/pattern", payload=payload)

    def credit(self):
        """Return the account balance.

        ``GET /ws/v1/account/balance``

        A successful body looks like::

            {
              "status": "success",
              "message": null,
              "data": {
                "balanceAmount": 5000,
                "balanceCount": 25,
                "details": [{"count": 25, "rate": 200, "amount": 5000}]
              }
            }

        ``balanceAmount`` is the balance in Toman.
        """
        return self._make_request("GET", "ws/v1/account/balance")

    def Delivery_check(self, bulk_id, status=None, page=None, limit=None):
        """Return the per-recipient report for one send request.

        ``GET /ws/v1/send_request/{send_request_id}/items``

        ``bulk_id`` is the send-request id returned in ``data`` by
        ``send_message`` or ``send_pattern``. Optional ``status`` filters the
        rows. Documented values are ``not-started``, ``in-queue``, ``sent``,
        ``send-failure``, ``delivered``, ``delivery-failure``,
        ``delivery-undetermined``, ``system-error``, and ``blacklist``.
        """
        params = {}
        if status is not None:
            params["status"] = status
        if page is not None:
            params["page"] = page
        if limit is not None:
            params["limit"] = limit
        endpoint = "ws/v1/send_request/{0}/items".format(bulk_id)
        return self._make_request("GET", endpoint, params=params or None)
