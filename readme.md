# DiaBites BMR/TDEE Calculation Module

Modul ini digunakan untuk menghitung estimasi kebutuhan energi harian pengguna DiaBites berdasarkan profil personal pengguna.

Flow utama modul:

```text
User Profile → BMR → TDEE → Single Item Calorie Budget
```

Modul ini mendukung sistem rekomendasi DiaBites dengan menghitung batas estimasi kalori yang dapat dialokasikan untuk satu produk makanan atau minuman kemasan.

---

## 1. Purpose

Modul ini bertanggung jawab untuk:

* Menerima data profil pengguna dari backend.
* Menghitung **BMR** menggunakan rumus Mifflin-St Jeor.
* Menghitung **TDEE** berdasarkan tingkat aktivitas pengguna.
* Menghitung **single item calorie budget** sebagai batas kalori untuk satu produk kemasan.
* Mengembalikan hasil perhitungan dalam format JSON agar mudah digunakan oleh backend dan recommendation engine.

Modul ini **bukan alat diagnosis medis**. Hasil perhitungan hanya berupa estimasi dan digunakan sebagai komponen pendukung pengambilan keputusan.

---

## 2. Calculation Flow

```text
1. User memasukkan profil:
   - age
   - sex
   - height_cm
   - weight_kg
   - diabetes_type
   - activity_level

2. Sistem melakukan validasi input.

3. Sistem menghitung BMR.

4. Sistem menghitung TDEE:
   TDEE = BMR × activity_multiplier

5. Sistem menghitung single item calorie budget:
   single_item_calorie_budget = TDEE × item_budget_ratio

6. Sistem mengembalikan hasil dalam format JSON.
```

---

## 3. Input Fields

| Field               |    Type | Required | Description                                                                      |
| ------------------- | ------: | :------: | -------------------------------------------------------------------------------- |
| `age`               | integer |    Yes   | Usia pengguna dalam tahun                                                        |
| `sex`               |  string |    Yes   | Jenis kelamin biologis pengguna: `male` atau `female`                            |
| `height_cm`         |   float |    Yes   | Tinggi badan pengguna dalam centimeter                                           |
| `weight_kg`         |   float |    Yes   | Berat badan pengguna dalam kilogram                                              |
| `diabetes_type`     |  string |    Yes   | Tipe diabetes pengguna: `type_1`, `type_2`, `gestational`, atau `other`          |
| `activity_level`    |  string |    Yes   | Tingkat aktivitas pengguna: `sedentary`, `light`, `moderate`, atau `very_active` |
| `item_budget_ratio` |   float |    No    | Rasio TDEE untuk satu produk kemasan. Default: `0.10`                            |

---

## 4. Accepted Input Values

### Sex

| Accepted Value | Description |
| -------------- | ----------- |
| `male`         | Male user   |
| `female`       | Female user |

Modul juga menerima beberapa alias seperti:

```text
male, m, pria, laki-laki, laki_laki
female, f, wanita, perempuan
```

### Diabetes Type

| Accepted Value | Description              |
| -------------- | ------------------------ |
| `type_1`       | Type 1 diabetes          |
| `type_2`       | Type 2 diabetes          |
| `gestational`  | Gestational diabetes     |
| `other`        | Other diabetes condition |

Modul juga menerima beberapa alias seperti:

```text
type 1, tipe 1, type_1, tipe_1
type 2, tipe 2, type_2, tipe_2
gestational, gestasional
other, lainnya
```

### Activity Level

| Activity Level | Multiplier | Description                              |
| -------------- | ---------: | ---------------------------------------- |
| `sedentary`    |        1.4 | Aktivitas rendah atau lebih banyak duduk |
| `light`        |        1.6 | Aktivitas fisik ringan                   |
| `moderate`     |        1.8 | Aktivitas fisik sedang                   |
| `very_active`  |        2.0 | Aktivitas fisik tinggi                   |

Modul juga menerima beberapa alias seperti:

```text
sedentary, low, rendah
light, ringan
moderate, sedang
very_active, very active, high, tinggi, aktif
```

---

## 5. Formula

### 5.1 BMR Formula

Modul menggunakan **Mifflin-St Jeor Equation**.

For male users:

```text
BMR = (10 × weight_kg) + (6.25 × height_cm) - (5 × age) + 5
```

For female users:

```text
BMR = (10 × weight_kg) + (6.25 × height_cm) - (5 × age) - 161
```

### 5.2 TDEE Formula

```text
TDEE = BMR × activity_multiplier
```

### 5.3 Single Item Calorie Budget Formula

```text
single_item_calorie_budget = TDEE × item_budget_ratio
```

Default value:

```text
item_budget_ratio = 0.10
```

Artinya, satu produk makanan atau minuman kemasan diberikan batas sekitar **10% dari estimasi kebutuhan energi harian pengguna**.

---

## 6. Example Request JSON

```json
{
  "age": 22,
  "sex": "male",
  "height_cm": 170,
  "weight_kg": 65,
  "diabetes_type": "type_2",
  "activity_level": "moderate",
  "item_budget_ratio": 0.1
}
```

---

## 7. Example Success Response JSON

```json
{
  "success": true,
  "data": {
    "user_profile": {
      "age": 22,
      "sex": "male",
      "height_cm": 170.0,
      "weight_kg": 65.0,
      "diabetes_type": "type_2",
      "activity_level": "moderate"
    },
    "energy_estimation": {
      "bmr_kcal_per_day": 1608,
      "tdee_kcal_per_day": 2894,
      "single_item_calorie_budget_kcal": 289,
      "activity_multiplier": 1.8,
      "item_budget_ratio": 0.1
    },
    "method": {
      "bmr_formula": "Mifflin-St Jeor Equation",
      "tdee_formula": "BMR x activity multiplier",
      "single_item_budget_formula": "TDEE x item budget ratio"
    },
    "warnings": [],
    "disclaimer": "This calculation is an estimate and is not a substitute for professional medical advice."
  }
}
```

---

## 8. Example Error Response JSON

Jika ada field wajib yang kosong atau tidak dikirim:

```json
{
  "success": false,
  "error": {
    "type": "ValueError",
    "message": "Missing required fields: ['age']"
  }
}
```

Jika nilai input tidak valid:

```json
{
  "success": false,
  "error": {
    "type": "ValueError",
    "message": "Invalid activity_level. Accepted values: [...]"
  }
}
```

---

## 9. How to Run

### 9.1 Activate Virtual Environment

For macOS/Linux:

```bash
source .venv/bin/activate
```

### 9.2 Run with Default Sample Input

```bash
python src/models/bmr_tdee_calculator.py
```

### 9.3 Run with JSON Input

```bash
echo '{
  "age": 22,
  "sex": "male",
  "height_cm": 170,
  "weight_kg": 65,
  "diabetes_type": "type_2",
  "activity_level": "moderate",
  "item_budget_ratio": 0.1
}' | python src/models/bmr_tdee_calculator.py
```

---

## 10. Suggested Project Structure

```text
diabites/
├── src/
│   └── models/
│       └── bmr_tdee_calculator.py
├── tests/
│   └── test_bmr_tdee_calculator.py
├── README.md
└── .venv/
```

---

## 11. Backend Integration Notes

Modul ini membaca JSON input dari **standard input** dan mengembalikan JSON output melalui **standard output**.

Backend dapat memanggil modul Python ini dengan mengirim data profil pengguna sebagai JSON, lalu membaca hasil perhitungan BMR/TDEE dari response JSON.

Backend perlu memeriksa field:

```json
"success": true
```

Jika `success` bernilai `true`, backend dapat mengambil nilai berikut:

```text
data.energy_estimation.bmr_kcal_per_day
data.energy_estimation.tdee_kcal_per_day
data.energy_estimation.single_item_calorie_budget_kcal
```

Jika `success` bernilai `false`, backend dapat mengambil pesan error dari:

```text
error.message
```

---

## 12. Example Usage in Recommendation Flow

Output dari modul ini dapat digunakan untuk membandingkan kalori aktual produk hasil OCR.

Contoh:

```text
single_item_calorie_budget = 289 kcal
actual_consumed_calories = 320 kcal
```

Maka recommendation engine dapat memberikan indikator bahwa produk melebihi budget kalori personal pengguna.

---

## 13. Limitation

* Modul ini hanya menghitung estimasi kebutuhan energi harian.
* Modul ini tidak menghitung kebutuhan gula, sodium, atau nutrisi medis secara klinis.
* `diabetes_type` tidak digunakan untuk mengubah rumus BMR/TDEE.
* `diabetes_type` hanya disimpan untuk digunakan oleh recommendation engine atau warning logic.
* Hasil perhitungan tidak menggantikan konsultasi dengan tenaga kesehatan profesional.

---

## 14. Status

Current module status:

```text
Ready for backend integration
```
