# Ажил 4. Synthetic өгөгдөл ба чанарын шалгалт

## 1. AI-ийн мэдээлэл

- AI туслах: Google Gemini
- Загвар: Hydrogen
- Огноо: 2026-12-18

## 2. Анхны prompt

Чи тестийн өгөгдөл боловсруулах QA инженер.

20 мөр зохиомол хэрэглэгчийн өгөгдлийг CSV форматаар үүсгэ.

Баганын бүтэц:
name,email,age,country,role

Шаардлага:
- PII агуулаагүй, бодит мэт боловч бүрэн зохиомол өгөгдөл байх.
- Бодит хүний хувийн мэдээлэл ашиглахгүй байх.
- Баганын нэрийг эхний мөрөнд оруулах.
- Толгой мөрөөс гадна 20 хэрэглэгчийн мэдээлэл үүсгэх.
- Зөвхөн CSV өгөгдөл буцаах.

## 3. AI-ийн анхны хариулт

```csv
name,email,age,country,role
Batbold Enkhbayar,batbold.enkhbayar@example.com,29,Mongolia,QA Engineer
Sarah Jenkins,sarah.jenkins@example.org,34,United States,Product Manager
Kenji Takahashi,kenji.takahashi@example.net,27,Japan,Backend Developer
Anu-Ujin Ganbaatar,anuujin.ganbaatar@example.com,24,Mongolia,UI/UX Designer
Lukas Mueller,lukas.mueller@example.org,41,Germany,DevOps Engineer
Sofia Martinez,sofia.martinez@example.net,31,Spain,Data Analyst
Liam O'Connor,liam.oconnor@example.com,36,Ireland,Engineering Manager
Min-ji Kim,minji.kim@example.org,26,South Korea,Frontend Developer
Noah Patel,noah.patel@example.net,33,Canada,Security Analyst
Temuulen Purev,temuulen.purev@example.com,28,Mongolia,Mobile Developer
Chloe Dubois,chloe.dubois@example.org,30,France,Scrum Master
Mateo Silva,mateo.silva@example.net,39,Brazil,Solutions Architect
Olivia Brown,olivia.brown@example.com,25,United Kingdom,QA Automation Engineer
Arjun Nair,arjun.nair@example.org,32,India,Site Reliability Engineer
Khaliunaa Erdene,khaliunaa.erdene@example.com,23,Mongolia,Junior Developer
Daniel Kowalski,daniel.kowalski@example.net,38,Poland,Database Administrator
Hannah Lindqvist,hannah.lindqvist@example.com,29,Sweden,Technical Writer
Ethan Nguyen,ethan.nguyen@example.org,27,Australia,Full Stack Developer
Elena Popova,elena.popova@example.net,35,Bulgaria,Business Analyst
Diego Torres,diego.torres@example.com,42,Mexico,System Administrator
```