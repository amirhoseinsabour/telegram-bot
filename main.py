from telebot import TeleBot,types
bot=TeleBot('8294632123:AAH_QNb54IFAotaq-8TH7F93GRQRR6Ba11g')
import sqlite3
DB_PATH ="create_db.db"
def create_tables():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS selected_courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# اجرا قبل از شروع ربات
create_tables()

def db_connect():
    return sqlite3.connect(DB_PATH)


# =================== آی‌دی ادمین ===================
ADMIN_IDS = [1723837643]  # جایگزین با ID تلگرام ادمین

# =================== ساخت کیبورد اصلی ===================
def build_main_menu(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True , row_width=2 )
    keyboard.row('حذف انتخاب ها', 'درس های انتخاب شده من')
    keyboard.row('انتخاب واحد')
    # اگر کاربر ادمین است، دکمه گزارش گیری هم اضافه می‌کنیم
    if message.from_user.id in ADMIN_IDS:
        keyboard.row('گزارش گیری')
    
    bot.send_message(
        message.chat.id,
        'سلام دانشجوی گرامی \n لطفا یکی از موارد زیر را انتخاب بکنید',
        reply_to_message_id=message.message_id,
        reply_markup=keyboard
    )

# =================== /start ===================
@bot.message_handler(commands=['start'])
def hellow_world(message):
    build_main_menu(message)

# =================== گزارش گیری ادمین ===================
@bot.message_handler(func=lambda m: m.text == "گزارش گیری")
def admin_report(message):
    if message.from_user.id not in ADMIN_IDS:
        bot.send_message(message.chat.id, "❌ شما اجازه دسترسی به این بخش را ندارید.")
        return

    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT courses.name, COUNT(selected_courses.user_id) 
        FROM selected_courses
        JOIN courses ON selected_courses.course_id = courses.id
        GROUP BY courses.id
    """)
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        bot.send_message(message.chat.id, "هیچ درسی هنوز انتخاب نشده است.")
        return

    text = "📊 گزارش تعداد انتخاب هر درس:\n\n"
    for name, count in rows:
        text += f"• {name}: {count} نفر\n"

    bot.send_message(message.chat.id, text)

# =================== بازگشت به منوی اصلی ===================
@bot.message_handler(func=lambda message: message.text == "🔙 بازگشت به منوی اصلی")
def back_to_main(message):
    build_main_menu(message)

# ------------------ انتخاب  واحد ------------------
@bot.message_handler(func=lambda message: message.text in ['انتخاب واحد'])
def choose_major(message):
    print("Received:", message.text)
    keyboard=types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("لیست دروس تخصصی")
    keyboard.row("لیست دروس جبرانی")
    keyboard.row("لیست دروس مهارت عمومی و اختیاری")
    keyboard.row("لیست دروس پیش دانشگاهی ")
    keyboard.row("🔙 بازگشت به منوی اصلی")
    bot.send_message(message.chat.id, f'لطفا نوع درس را انتخاب کنید: {message.text}:', reply_markup=keyboard)   

@bot.message_handler(func=lambda message: message.text in ["لیست دروس تخصصی", "لیست دروس جبرانی", "لیست دروس مهارت عمومی و اختیاری", "لیست دروس پیش دانشگاهی"])
def show_courses(message):
    # نگاشت متن دکمه به دسته‌بندی دیتابیس
    category_dict = {
        "لیست دروس تخصصی": "تخصصی",
        "لیست دروس جبرانی": "جبرانی",
        "لیست دروس مهارت عمومی و اختیاری": "اختیاری و عمومی",
        "لیست دروس پیش دانشگاهی": "پیش دانشگاهی"
    }
   
    
    category = category_dict[message.text]
    
    # گرفتن درس‌ها از دیتابیس
    conn = sqlite3.connect("C:/Users/Elecomp/Desktop/telegram_bot/create_db.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM courses WHERE category=?", (category,))
    courses = cursor.fetchall()
    conn.close()
    
     # ساخت کیبورد اینلاین برای نمایش درس‌ها
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    for course_id, course_name in courses:
        button = types.InlineKeyboardButton(text=course_name, callback_data=f"select_{course_id}")
        keyboard.add(button)
        # دکمه بازگشت
    keyboard.add(types.InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_categories"))
    bot.send_message(message.chat.id, "در حال بارگذاری دروس...", reply_markup=types.ReplyKeyboardRemove())
    bot.send_message(message.chat.id, f"دروس {category}:", reply_markup=keyboard)

# ------------------ کال‌بک بازگشت از اینلاین ------------------
@bot.callback_query_handler(func=lambda call: call.data == "back_to_categories")
def back_inline(call):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("لیست دروس تخصصی")
    keyboard.row("لیست دروس جبرانی")
    keyboard.row("لیست دروس مهارت عمومی و اختیاری")
    keyboard.row("لیست دروس پیش دانشگاهی")
    keyboard.row("🔙 بازگشت به منوی اصلی")

    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, "لطفا نوع درس را انتخاب کنید:", reply_markup=keyboard)

# هندلر کال‌بک برای کلیک روی دکمه‌ها
@bot.callback_query_handler(func=lambda call: call.data.startswith("select_"))
def handle_course_selection(call):
    course_id = call.data.split("_")[1]
    bot.answer_callback_query(call.id, f"شما درس شماره {course_id} را انتخاب کردید ✅")

 # =================== قسمت اضافه شده ===================
    user_id = call.from_user.id
    conn = db_connect()
    cursor = conn.cursor()
    # جلوگیری از انتخاب تکراری
    cursor.execute("SELECT * FROM selected_courses WHERE user_id=? AND course_id=?", (user_id, course_id))
    if not cursor.fetchone():
        cursor.execute("INSERT INTO selected_courses (user_id, course_id) VALUES (?, ?)", (user_id, course_id))
        conn.commit()
    conn.close()
    # ==============================================

    bot.answer_callback_query(call.id, f"شما درس شماره {course_id} را انتخاب کردید ✅")

  
# ============================= نمایش انتخاب‌های دانشجو ============================
@bot.message_handler(func=lambda m: m.text == "درس های انتخاب شده من")
def show_my_courses(message):
    user_id = message.from_user.id

    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT courses.name 
        FROM selected_courses
        JOIN courses ON selected_courses.course_id = courses.id
        WHERE selected_courses.user_id = ?
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        bot.send_message(message.chat.id, "❗ هنوز هیچ درسی انتخاب نکرده‌اید.")
        return

    text = "📘 لیست درس‌های انتخاب شده:\n\n"
    for name in rows:
        text += f"• {name[0]}\n"

    bot.send_message(message.chat.id, text)


# ============================= حذف انتخاب‌ها ============================
@bot.message_handler(func=lambda m: m.text == "حذف انتخاب ها")
def delete_my_courses(message):
    user_id = message.from_user.id

    conn = db_connect()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM selected_courses WHERE user_id=?", (user_id,))
    conn.commit()
    conn.close()

    bot.send_message(message.chat.id, "🗑️ همه انتخاب‌های شما با موفقیت حذف شد.")


bot.polling(none_stop=True)