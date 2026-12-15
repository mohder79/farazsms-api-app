# Faraz SMS API

This Python module is a small client for the Faraz SMS web service. It sends a simple SMS, sends a pattern SMS, reads the account balance, and reads the per-recipient delivery report.

Faraz SMS operates its own independent web service.

- Base URL: `https://api.iranpayamak.com`
- Authentication: `Api-Key` header
- Documentation: [docs.farazsms.com](https://docs.farazsms.com)
- Endpoint reference: [web-service-llms.txt](https://panel.iranpayamak.com/web-service-llms.txt)
- Official PyPI package: [`farazsms`](https://pypi.org/project/farazsms/) (`pip install farazsms`)

The `farazsms` package is the official client and covers the full web service. This repository keeps the `FarazSms` class used by the examples below and by the desktop app in `exe_app`.

# Install

```bash
pip install -r requirements.txt
```

# Usage

```python
from arazsms_api import FarazSms

faraz_sms = FarazSms("YOUR_API_KEY")
```

The default sender line is `90008361`. Pass `line_number` to the constructor, or to a send method, to use another line from the panel. Recipient numbers use the form `09120000000`.

# Send SMS

```python
recipient_numbers = ["09120000000", "09130000000"]
message_content = "Hello, this is a test message."

response = faraz_sms.send_message(recipient_numbers, message_content)
print(response)
# Successful body: {"status": "success", "data": 407328, "messages": null}
# data is the send-request id
```

# Send a pattern

Pattern send is the recommended method when the text is an approved template.

```python
response = faraz_sms.send_pattern(
    "PATTERN_CODE",
    "09120000000",
    {"code": "1234"},
)
print(response)
```

# Check account balance

```python
credit_info = faraz_sms.credit()
print(credit_info["data"]["balanceAmount"])  # Toman
```

# Check message delivery

```python
send_request_id = response["data"]
delivery_status = faraz_sms.Delivery_check(send_request_id)
print(delivery_status)
```

`Delivery_check` calls `GET /ws/v1/send_request/{send_request_id}/items`. You can filter with `status` (`delivered`, `blacklist`, and the other values listed in the reference).

# Note

Replace `YOUR_API_KEY` and `PATTERN_CODE` with a key and pattern from the Faraz SMS panel. Create the key under Web service, then Access keys.

# درباره پروژه

این ماژول پایتون یک کلاینت کوچک برای وب‌سرویس فراز اس ام اس است. با آن می‌توان پیامک ساده، پیامک پترن، موجودی حساب و گزارش تحویل هر گیرنده را دریافت کرد.

فراز اس ام اس سرویس وب مستقل خود را دارد.

- آدرس پایه: `https://api.iranpayamak.com`
- احراز هویت: سربرگ `Api-Key`
- مستندات: [docs.farazsms.com](https://docs.farazsms.com)
- مرجع نقطه‌پایان‌ها: [web-service-llms.txt](https://panel.iranpayamak.com/web-service-llms.txt)
- بستهٔ رسمی در PyPI: [`farazsms`](https://pypi.org/project/farazsms/) (`pip install farazsms`)

بستهٔ `farazsms` کلاینت رسمی است و همهٔ وب‌سرویس را پوشش می‌دهد. این مخزن کلاس `FarazSms` را برای نمونه‌های زیر و برنامهٔ دسکتاپ در `exe_app` نگه می‌دارد.

# نصب

```bash
pip install -r requirements.txt
```

# راهنمای استفاده

```python
from arazsms_api import FarazSms

faraz_sms = FarazSms("YOUR_API_KEY")
```

خط پیش‌فرض فرستنده `90008361` است. برای خط دیگری از پنل، `line_number` را به سازنده یا به متد ارسال بدهید. شمارهٔ گیرنده به شکل `09120000000` است.

# ارسال پیام

```python
recipient_numbers = ["09120000000", "09130000000"]
message_content = "سلام، این یک پیام آزمایشی است."

response = faraz_sms.send_message(recipient_numbers, message_content)
print(response)
```

# ارسال پترن

```python
response = faraz_sms.send_pattern(
    "PATTERN_CODE",
    "09120000000",
    {"code": "1234"},
)
print(response)
```

# بررسی موجودی حساب

```python
credit_info = faraz_sms.credit()
print(credit_info["data"]["balanceAmount"])
```

# بررسی وضعیت تحویل پیام

```python
send_request_id = response["data"]
delivery_status = faraz_sms.Delivery_check(send_request_id)
print(delivery_status)
```

# توجه

`YOUR_API_KEY` و `PATTERN_CODE` را با کلید و پترن واقعی پنل فراز اس ام اس جایگزین کنید. کلید را از بخش وب‌سرویس، سپس کلیدهای دسترسی، بسازید.
