from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from . import mongo

class User(UserMixin):
    def __init__(self, username, password_hash=None, school_name=None, _id=None):
        self.id = str(_id) if _id else None
        self.username = username
        self.password_hash = password_hash
        self.school_name = school_name

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


def add_user(username, password_hash, school_name):
    return mongo.db.users.insert_one({
        "username": username,
        "password_hash": password_hash,
        "school_name": school_name
    }).inserted_id


def get_user_by_username(username):
    return mongo.db.users.find_one({"username": username})


def get_user_by_id(user_id):
    from bson import ObjectId
    return mongo.db.users.find_one({"_id": ObjectId(user_id)})

# -----------------------------
# Question model helpers
# -----------------------------
def add_question(data):
    mongo.db.questions.insert_one(data)

def get_questions(filter_query=None):
    return list(mongo.db.questions.find(filter_query or {}))

def delete_question(question_id):
    from bson import ObjectId
    mongo.db.questions.delete_one({"_id": ObjectId(question_id)})

def get_distinct_values(field):
    return mongo.db.questions.distinct(field)

def seed_sample_data():
    # Run only if no questions exist
    if mongo.db.questions.count_documents({}) > 0:
        return
    samples = [
        {"standard":"10","subject":"Math","chapter":"Algebra","category":"mcq",
         "text":"What is the value of x if 2x+3=7?\nA)1 B)2 C)3 D)4", "image_filename": None},
        {"standard":"10","subject":"Math","chapter":"Algebra","category":"short",
         "text":"Solve the equation: x^2 - 5x +6 =0", "image_filename": None},
        {"standard":"10","subject":"Math","chapter":"Calculus","category":"long",
         "text":"Explain the fundamental theorem of calculus.", "image_filename": None},
        {"standard":"10","subject":"Science","chapter":"Electricity","category":"mcq",
         "text":"Which is the SI unit of current?\nA)Volt B)Ampere C)Ohm D)Watt", "image_filename": None},
        {"standard":"10","subject":"Science","chapter":"Optics","category":"fill_blank",
         "text":"The phenomenon of bending of light is called _____.", "image_filename": None},
    ]
    mongo.db.questions.insert_many(samples)
