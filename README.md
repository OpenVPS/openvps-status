# openvps-status

[العربية](#العربية) | [English](#english)

---

## English

A tiny uptime checker. It checks HTTP URLs and TCP ports, then writes `status.json` and a simple static `status.html` you can host anywhere (Nginx, GitHub Pages, any static host). Python 3.8+, no dependencies.

> Community tool. It is not the official OpenVPS status page and does not read any OpenVPS internal data. It only checks what you list in `targets.json`. The sample file includes the public OpenVPS hosts (`openvps.dev`, `docs.openvps.dev`, `api.openvps.dev`). The API check treats 200, 401 and 403 as "reachable" because the documented API needs a key. Change `expected_status` if you want something different.

### Use

```bash
git clone https://github.com/OpenVPS/openvps-status.git
cd openvps-status
python3 status.py targets.json ./public
```

- Prints `UP` or `DOWN` for each target.
- Exit code is `1` if anything is down, so cron or a monitor can alert on it.
- Output: `public/status.json`, `public/status.html` (create the folder first: `mkdir public`).

### Targets (`targets.json`)

```json
{ "name": "My site", "type": "http", "url": "https://example.com", "expected_status": [200], "timeout": 10 }
{ "name": "My SSH",  "type": "tcp",  "host": "203.0.113.10", "port": 22 }
```

`expected_status` is optional. Without it, any 2xx or 3xx counts as up.

### Run every 5 minutes with cron

```bash
*/5 * * * * cd /opt/openvps-status && python3 status.py targets.json /var/www/status >> /var/log/status.log 2>&1
```

### Notes

- This checks from one place only. A site can be up for you and down for others.
- No secrets are needed or stored. Do not put API keys or tokens in `targets.json`.

---

## العربية

أداة صغيرة لمراقبة التوقف (Uptime). بتفحص روابط HTTP ومنافذ TCP وبتكتب `status.json` وصفحة `status.html` بسيطة تقدر ترفعها على أي استضافة (Nginx أو GitHub Pages أو غيره). بايثون 3.8 أو أحدث، من غير مكتبات.

> أداة مجتمعية. مش صفحة الحالة الرسمية لـ OpenVPS ومش بتقرأ أي بيانات داخلية. هي بتفحص بس اللي تكتبه في `targets.json`. الملف التجريبي فيه المواقع العامة (`openvps.dev` و`docs.openvps.dev` و`api.openvps.dev`). فحص الـ API بيعتبر 200 و401 و403 "شغال" لأن الـ API الموثق محتاج مفتاح. غيّر `expected_status` لو عايز غير كده.

### الاستخدام

```bash
git clone https://github.com/OpenVPS/openvps-status.git
cd openvps-status
mkdir public
python3 status.py targets.json ./public
```

- بيطبع `UP` أو `DOWN` لكل هدف.
- كود الخروج `1` لو أي حاجة واقعة، فتقدر تعمل عليه تنبيه من cron.
- الناتج: `public/status.json` و`public/status.html`.

### الأهداف (`targets.json`)

الأنواع: `http` (بـ `url`) و`tcp` (بـ `host` و`port`). `expected_status` اختياري، ومن غيره أي كود 2xx أو 3xx يعتبر شغال.

### التشغيل كل 5 دقائق بـ cron

```bash
*/5 * * * * cd /opt/openvps-status && python3 status.py targets.json /var/www/status >> /var/log/status.log 2>&1
```

### ملاحظات

- الفحص من مكان واحد بس. ممكن الموقع يشتغل عندك وواقع عند غيرك.
- مفيش أسرار مطلوبة. متحطش مفاتيح API في `targets.json`.

## License

MIT
