# winspeed-mssql-openwebui

Open WebUI Tool สำหรับ query ข้อมูลจาก Winspeed accounting software (Prosoft) ผ่าน MSSQL

> ดัดแปลงมาจาก [pragmaTH/winspeed-mssql](https://github.com/pragmaTH/winspeed-mssql) OpenClaw AgentSkill

---

## 📦 ติดตั้ง

### 1. ติดตั้ง dependency

```bash
pip install pymssql
```

### 2. เพิ่ม Tool ใน Open WebUI

1. ไปที่ **Settings → Tools → + New Tool**
2. อัปโหลดหรือ paste เนื้อหาจาก `tools/winspeed_mssql.py`
3. กด **Save**

### 3. ตั้งค่า Valves (Credentials)

ใน Tool settings ให้กรอก:

| Valve | ค่า |
|-------|-----|
| `WINSPEED_SERVER` | IP ของ MSSQL server (เช่น `192.168.30.135`) |
| `WINSPEED_PORT` | `1433` |
| `WINSPEED_USERNAME` | username (เช่น `bot01`) |
| `WINSPEED_PASSWORD` | password |
| `WINSPEED_DATABASE` | `Winspeed_Pragma2018` |
| `MAX_ROWS` | จำนวนแถวสูงสุดต่อ query (default: `500`) |

---

## 🛠️ Functions

### `query_winspeed(sql: str) -> str`
รัน SELECT query และคืนผลเป็น JSON

```
ตัวอย่าง: "SELECT TOP 10 DocuDate, CustCode, NetAmnt FROM SOInvHD ORDER BY DocuDate DESC"
```

### `list_tables() -> str`
แสดงรายชื่อ tables และ views ทั้งหมด

### `describe_table(table_name: str) -> str`
แสดง column definitions ของ table ที่ระบุ

---

## 🔒 ข้อจำกัด

- **Read-only เท่านั้น** — อนุญาตเฉพาะ SELECT / WITH...SELECT
- บล็อก: `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `CREATE`, `EXEC`, `TRUNCATE`
- ข้อมูล Thai text ใช้ charset `TIS-620` (decode อัตโนมัติ)

---

## 📋 ตัวอย่างการใช้งาน

```sql
-- ยอดขายเดือนล่าสุด
SELECT TOP 20 DocuDate, CustCode, NetAmnt, VatAmnt
FROM SOInvHD
WHERE DocuDate >= '2025-04-01'
ORDER BY DocuDate DESC

-- รายการ VAT ขาย
SELECT VatDate, DocuNo, CustName, BaseAmnt, VatAmnt
FROM VTVAT
WHERE VatType='2' AND FromFlag=107
AND PeriodID='202504'

-- AR Aging
SELECT CustCode, DocuDate, NetAmnt, CreditEndDate
FROM EMCustTran
WHERE DocuType IN (107,109,110,201,202,115)
AND DocuStatus <> 'C'
AND ReplaceFlag <> 'Y'
```

---

## 🔗 Related

- **OpenClaw AgentSkill:** [pragmaTH/winspeed-mssql](https://github.com/pragmaTH/winspeed-mssql)
- ข้อมูล schema และ business rules ดูได้ที่ `references/schema.md` ใน repo ต้นทาง

---

*Maintained by Pragma Technology / Malai Finance Agent 💰*
