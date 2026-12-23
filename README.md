# הרצאות למבקרי הפנים בחברות הממשלתיות

ד״ר שי צבאן.

## ההרצאה: העובד שאף אחד לא גייס

הרצאה של שעה ליום העיון ב-29.12.2026: עבודת ביקורת עם בינה מלאכותית, וביקורת על השימוש בה.

- ההרצאה: https://shaytsaban.github.io/internal-auditors-lectures/lecture/
- תצוגת קריאה, עם הסבר בכתב לכל שקופית: https://shaytsaban.github.io/internal-auditors-lectures/lecture/?read
- ערכת העבודה למשתתפים: https://shaytsaban.github.io/internal-auditors-lectures/kit/

### על מה היא בנויה

כל מספר, ציטוט ומסך בהרצאה מגיע ממסמך שפורסם לציבור, או מהרצה מתועדת של Claude על המסמכים האלה ב-23.12.2026. אין בה חברה, נוהל או ממצא מומצאים.

| המקור | למה שימש |
|---|---|
| [חוזר רשות החברות, סעיף 2.6, נוסח 2019](https://www.gov.il/BlobFolder/policy/gca-hozrim-folder-hr/he/files_Regulations_gca-hozrim-folder-hr.pdf) | מטריצת החובות, לוח המועדים, 12 השאלות |
| [תקנות חובת המכרזים, חוברת החשב הכללי, 2022](https://www.gov.il/BlobFolder/generalpage/trainings-array/he/files_trainings_Requierd-Tenders-Law.pdf) ו[נוסח ישן](https://www.btl.gov.il/Laws1/02_0071_100000.pdf) | תוכנית הביקורת, השוואת הנוסחים |
| [מבקר המדינה, מאי 2023, התקשרויות תקשוב בפטור ממכרז](https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/2023/2023.5-Cyber/2023.5-Cyber-101-Tikshuv.pdf) | בדיקות הנתונים והתרשים |
| [קובץ התקשרויות, רבעון 3 של 2025, אתר חופש המידע](https://www.gov.il/BlobFolder/dynamiccollectorresultitem/forein3_2025/he/repository-of-answers_ministry-of-foreign-affairs_forein3_2025.xlsx) | בדיקות הנתונים, טיוטת הממצא |
| [הנחיה 1.1.31](https://www.gov.il/BlobFolder/policy/secure_use_of_chat_based_on_ai/he/meshilut_Secure%20use%20of%20chat%20based%20on%20AI.pdf) ו[המדריך הממשלתי, נספח ד׳](https://www.gov.il/BlobFolder/news/ai-guide/he/DL-57390%20AI%20Responsible%20Use%20Manual-hebrew.pdf) | תוכנית הביקורת על שימוש בבינה |
| [שאלון מבקר המדינה, 2026](https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/2026/2026-Parallel-Audit-on-AI-Questionnaire.pdf) ו[סקר בנק ישראל והמכון הישראלי לדמוקרטיה](https://www.idi.org.il/books/64529) | נתוני השימוש |

הרשימה המלאה, כולל עמודי הפרטיות של הספקים, נמצאת בערכה.

### איך נעשו ההרצות, ומה הן לא מוכיחות

- כל בקשה הורצה פעם אחת, ב-Claude. בכלי אחר או בגרסה אחרת התוצאה עשויה להיות אחרת.
- המסכים הם שחזור מעוצב. ההוראה והפלט אמיתיים, ומקוצרים.
- הציטוטים הושוו למקור, והמספרים חושבו מחדש בקוד נפרד. במקום אחד נמצא הפרש, והוא מוצג בהרצאה.
- הבדיקה על קובץ ההתקשרויות הסתיימה בתצפית שדורשת בירור, ולא בממצא. אין כאן קביעה על המשרד או על ספק.

### הפעלה

חץ שמאלה או רווח מקדמים שלב, חץ ימינה חוזר. F למסך מלא, T לתוכן, R לתצוגת קריאה, B למסך שחור. גם שלט מצגות עובד. ההרצאה היא קובץ אחד, ועובדת גם בלי אינטרנט.

### הנגשה

- כל הפעולות זמינות מהמקלדת.
- קורא מסך מקריא כל שלב שמופיע על המסך.
- לכל שקופית יש הסבר כתוב, שכולל את הטבלאות ואת נתוני התרשימים. בטלפון הוא נפתח אוטומטית.
- מי שביקש במערכת ההפעלה פחות תנועה מקבל מצגת בלי הנפשות.
- צבע אינו הסימן היחיד: לכל סימון יש גם מילה או צורה.

### עריכה

- `lecture/src/slides.py`: השקופיות. `parts.py`: רכיבים. `deck.css`, `deck.js`: העיצוב וההפעלה.
- `python3 lecture/src/build.py` בונה את `lecture/index.html` ובודק ניסוח.
- `kit/src/kit_data.py` ו-`kit/src/data/`: תוכן הערכה. `python3 kit/src/build.py` בונה את `kit/index.html` ואת קובץ ה-Skill.
- `python3 kit/src/workbook.py` בונה את חוברת האקסל. אחריו פותחים את הקובץ ושומרים, כדי שהנוסחאות יחושבו. את `kit/toolkit.docx` עורכים ידנית.
- הערות המרצה אינן כאן, כי המאגר והאתר פומביים.

## ארבע הרצאות אפשריות

המצגת הראשונה, עם ארבע אפשרויות להרצאה של 60 עד 75 דקות: https://shaytsaban.github.io/internal-auditors-lectures/

- `index.html`: המצגת, קובץ אחד שנפתח בכל דפדפן.
- `src/parts/`: השקפים לפי פרקים.
- `src/build.py`: בונה את `index.html` מהחלקים, ובודק ניסוח וקישורים.
