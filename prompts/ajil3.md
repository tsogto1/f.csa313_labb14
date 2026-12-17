# Ажил 3. Self-healing ба семантик локатор

## 1. AI-ийн мэдээлэл

- AI туслах: Google Gemini
- Загвар: Hydrogen
- Огноо: 2026-12-18

## 2. AI-д өгсөн prompt

Чи Playwright автомат тестийн туршлагатай QA инженер.

Миний Playwright тест өмнө нь дараах локатор ашиглаж байсан.

await page.locator('#loginBtn').click();

Гэвч веб хуудасны шинэ хувилбар дээр дараах алдаа гарсан.

TimeoutError: locator.click: Timeout 10000ms exceeded.
waiting for locator('#loginBtn')

Доорх demo-v2.html файлын DOM бүтцийг шинжилж:

1. Хуучин локатор яагаад ажиллахгүй болсныг тайлбарла.
2. Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго.
3. Санал болгосон локаторын итгэлцлийн үндэслэлийг тайлбарла.
4. Playwright TypeScript-д ашиглах локаторын кодыг өг.

demo-v2.html:
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>

## 3. demo-v2.html файлын DOM бүтэц
 
```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```


## 4. AI-ийн хариулт
 
### 1. Хуучин локатор яагаад ажиллахгүй болсон бэ?
 
Шинэ хувилбарын (`demo-v2.html`) DOM бүтцэд `id="loginBtn"` атрибуттай элемент огт байхгүй болсон байна. Шинэчилсэн загварт нэвтрэх товчлуур дараах байдлаар өөрчлөгдсөн:
 
```html
<button class="btn btn-primary" type="submit">Нэвтрэх</button>
```
 
Тиймээс Playwright `#loginBtn` ID-г хуудаснаас хайгаад олохгүй, 10 секундийн хүлээлтийн хугацаа дууссаны дараа `TimeoutError` алдаа шидэж байна.
 
### 2. Санал болгох шинэ локатор
 
Playwright-ийн зөвлөмж (user-facing locators) ёсоор ARIA role болон харагдах текстэд тулгуурласан дараах локаторыг ашиглах нь хамгийн оновчтой:
 
```typescript
page.getByRole('button', { name: 'Нэвтрэх' })
```
 
Хэрэв ирээдүйд ижил төстэй тексттэй өөр товчлуур (жишээ нь: *«Google-ээр нэвтрэх»*) нэмэгдэх эрсдэлтэй гэж үзвэл `exact: true` тохиргоог нэмж нарийвчлах боломжтой.
 
### 3. Итгэлцлийн үндэслэл
 
* **Хэрэглэгчийн харах өнцгөөс тестлэдэг:** Хэрэглэгч болон screen reader-үүд товчийг ID эсвэл CSS класс-аар нь бус, «Нэвтрэх» гэсэн нэр болон товч (`button`) гэдэг үүргээр нь таньдаг.
* **Загварын өөрчлөлтөд тэсвэртэй:** Цаашид `id`, `class` (`.btn`, `.btn-primary`) эсвэл HTML-ийн бүтэц дахин өөрчлөгдсөн ч харагдах үүрэг болон текст нь хэвээр үлдвэл тест эвдрэхгүй.
* **CSS селектортой харьцуулахад давуу:** `button[type="submit"]` эсвэл `.btn-primary` нь хуудсанд өөр форм эсвэл ижил загвартай товч нэмэгдвэл олон элемент давхардуулан олох (strict mode violation) эрсдэлтэй. Харин `getByRole` нь одоогийн DOM-д энэ товчлуурыг цор ганцаар нь, алдаагүй ялган авна.
 
### 4. Playwright TypeScript код
 
```typescript
// Үндсэн хувилбар
await page.getByRole('button', { name: 'Нэвтрэх' }).click();
 
// Хэрэв текстийг яг таг тулгаж шалгах шаардлагатай бол
await page.getByRole('button', { name: 'Нэвтрэх', exact: true }).click();
```
 
Хэрэв та форм дүүргэх хэсгийг хамтад нь шинэчилж байгаа бол оролтын талбаруудаа мөн адил `page.getByPlaceholder('И-мэйл хаяг')` болон `page.getByPlaceholder('Нууц үг')` байдлаар авбал тест бүхэлдээ илүү тогтвортой болно.
 