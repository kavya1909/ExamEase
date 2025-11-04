ExamEase — Smart Question Paper Generator
==========================================

ExamEase is a web-based platform that simplifies question paper creation for teachers and schools.
Each school gets its own private space — allowing teachers to collaboratively upload, organize, and generate question papers (in PDF and DOCX) with embedded images and categorized question types.

------------------------------------------
FEATURES
------------------------------------------
- School-based Multi-user Access
  Each school has isolated data (classes, subjects, chapters, and questions).
  Users from the same school can view and share questions collaboratively.

- Smart Question Upload
  Add questions manually or import via Excel/CSV.
  Upload accompanying images (stored securely in MongoDB).
  Supports bulk upload of questions + images in one go.

- Paper Generation
  Auto-generate DOCX or PDF question papers with section headers, marks, and formatted layouts.
  Embedded images appear automatically in the paper.

- Secure & Scalable
  Uses Flask + MongoDB Atlas for cloud-based, multi-tenant operation.
  Passwords hashed with industry-standard security practices.

- User-friendly Interface
  Clean Bootstrap UI.
  Intuitive dashboard for managing subjects, standards, and chapters.

------------------------------------------
TECH STACK
------------------------------------------
Backend: Flask (Python)
Database: MongoDB Atlas (Flask-PyMongo)
Frontend: HTML, Bootstrap 5, Jinja2 Templates
File Generation: WeasyPrint (PDF), python-docx (DOCX)
Hosting: Render
Authentication: Flask-Login

------------------------------------------
INSTALLATION (LOCAL SETUP)
------------------------------------------
1. Clone the Repository
   git clone https://github.com/<your-username>/ExamEase.git
   cd ExamEase

2. Create a Virtual Environment
   python -m venv venv
   venv\Scripts\activate  (on Windows)
   source venv/bin/activate  (on macOS/Linux)

3. Install Dependencies
   pip install -r requirements.txt

4. Create a .env File
   MONGO_URI="mongodb+srv://<username>:<password>@cluster0.mongodb.net/question_paper_db?retryWrites=true&w=majority"
   SECRET_KEY="your-secret-key"
   FLASK_ENV=development

5. Run the App
   python run.py

   Then open http://127.0.0.1:5000 in your browser.


------------------------------------------
HOW TO USE
------------------------------------------
1. Register
   - Enter username, password, and school name.
   - Users from the same school share the same dataset.

2. Add or Import Questions
   - Add questions manually or import via Excel/CSV with images.

3. Generate Papers
   - Choose subject, standard, and chapter.
   - Download PDF or DOCX instantly.

------------------------------------------
AUTHOR
------------------------------------------
Kavya Patel
Built with ❤️ using Flask and MongoDB Atlas.
Hosted on Render: https://examease.onrender.com
