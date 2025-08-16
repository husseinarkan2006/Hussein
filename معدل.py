# bot.py

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8176766812:AAH9A7yPg3rZ2CDwDnZbaF3vZUuON-JKFkQ"

# المواد وعدد الوحدات
UNITS = {
    "Chemistry": 6,
    "Physics": 6,
    "Biology": 6,
    "Dental anatomy": 6,
    "Human anatomy": 4,
    "Computer": 4,
    "Terminology": 2,
    "Human right": 2,
}

# التحويل من التقدير إلى درجة رقمية
GRADE_MAP = {
    "ممتاز": 95,
    "جيد جداً": 85,
    "جيد": 75,
    "متوسط": 65,
    "مقبول": 55,
    "راسب": None  # راسب ما يُحسب
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    مادة_list = "\n".join([f"- {m}" for m in UNITS])
    await update.message.reply_text(
        f"أهلاً! أرسل لي درجاتك بالتقديرات بهالطريقة:\n"
        f"`اسم المادة: التقدير`\n\n"
        f"مثال:\n"
        f"Chemistry: جيد جداً\n"
        f"Physics: متوسط\n\n"
        f"المواد المتوفرة هي:\n{مادة_list}\n\n"
        f"وعندما تخلص، أرسل: `احسب`\n"
        f"راح أنطتلك النتيجة بالمعدل والتراكمي ☑️",
        parse_mode="Markdown"
    )

# تخزين البيانات لكل مستخدم
user_data = {}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text.strip()

    if text.lower() == "احسب":
        entries = user_data.get(uid, {})
        if not entries:
            await update.message.reply_text("ما أرسلت درجات بعد، أرسل درجات أول.")
            return

        total_score = 0
        total_units = 0
        skipped = []

        for mat, grade in entries.items():
            units = UNITS.get(mat, 0)
            score = GRADE_MAP.get(grade)
            if score is None:
                skipped.append(mat)
                continue
            total_score += score * units
            total_units += units

        if total_units == 0:
            await update.message.reply_text("ماكو مواد محسوبة (علّم راسب أو ما أرسال المادة).")
        else:
            avg = total_score / total_units
            cpa = avg * 0.05
            await update.message.reply_text(
                f"📊 **النتيجة:**\n"
                f"المواد المحسوبة: {total_units} وحدة\n"
                f"المعدل من 100: **{avg:.2f}**\n"
                f"التراكمي 5%: **{cpa:.2f}**\n"
                f"{'(تم تجاهل المواد الراسبة)' if skipped else ''}"
            , parse_mode="Markdown")
        user_data[uid] = {}
        return

    # معالجة رسالة مادة: ["اسم: تقدير"]
    if ":" in text:
        try:
            mat, grade = [part.strip() for part in text.split(":",1)]
            if mat not in UNITS:
                await update.message.reply_text(f"المادة *{mat}* غير موجودة، تأكد من الاسم.", parse_mode="Markdown")
            elif grade not in GRADE_MAP:
                await update.message.reply_text("الدرجة غير مفهومة. استخدم: ممتاز، جيد جداً، جيد، متوسط، مقبول، راسب")
            else:
                user_data.setdefault(uid, {})[mat] = grade
                await update.message.reply_text(f"تم اعتماد {mat} = {grade}")
        except:
            await update.message.reply_text("اكتبها بالصيغة: *اسم المادة: التقدير*", parse_mode="Markdown")
    else:
        await update.message.reply_text("مافهمت. يمديك تدخل: *اسم المادة: التقدير*، أو ترسل *احسب* لعندجهز المعدل.", parse_mode="Markdown")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()