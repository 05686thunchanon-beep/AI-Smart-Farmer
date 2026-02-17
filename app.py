import streamlit as st
import pandas as pd
import random
import time

# ==========================================
# 1. SETUP & CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="AI Smart Farmer (Custom)",
    page_icon="🌾",
    layout="wide"
)

# ตั้งค่า Session State (ความจำระบบ)
if "messages" not in st.session_state:
    st.session_state.messages = []
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None

# ==========================================
# 2. DATA SIMULATION (แก้ใหม่ให้ฉลาดขึ้น)
# ==========================================

def get_weather_data(location):
    """
    จำลองสภาพอากาศโดยดูจาก 'ชื่อจังหวัด' ที่ผู้ใช้พิมพ์
    """
    loc = location.lower()
    
    # Logic จำลองอากาศตามภูมิภาค
    if any(x in loc for x in ['เชียง', 'น่าน', 'พะเยา', 'เหนือ', 'เลย']):
        # ภาคเหนือ/อีสานบน: อากาศเย็น
        return {'temp': random.randint(18, 28), 'humidity': 60, 'condition': 'อากาศเย็น/หมอกลง'}
    elif any(x in loc for x in ['ใต้', 'ภูเก็ต', 'กระบี่', 'สงขลา', 'ชุมพร']):
        # ภาคใต้: ฝนตกชุก
        return {'temp': random.randint(28, 32), 'humidity': 90, 'condition': 'ฝนตกหนัก'}
    else:
        # ภาคกลาง/ทั่วไป: ร้อน
        return {'temp': random.randint(33, 39), 'humidity': 50, 'condition': 'แดดจัด'}

def get_market_prices():
    return {
        'ทุเรียน': 180, 'กล้วยหอม': 25, 'ข้าวหอมมะลิ': 14,
        'มันสำปะหลัง': 2.8, 'เมล่อน': 90, 'พริกขี้หนู': 60,
        'ยางพารา': 55
    }

# ==========================================
# 3. AI LOGIC (ระบบตัดสินใจ)
# ==========================================

def ai_recommendation_engine(soil, water, temp, prices):
    """
    วิเคราะห์พืชจาก ดิน + น้ำ + อุณหภูมิ
    """
    candidates = []
    
    # --- กฎสำหรับดินเหนียว ---
    if soil == 'ดินเหนียว':
        if water == 'น้ำฝน (รอฤดูกาล)':
            candidates.append({'name': 'ข้าวนาปี', 'price': 12, 'reason': 'ดินเหนียวเก็บน้ำฝนได้ดี เหมาะทำนาปี'})
        elif water == 'ระบบชลประทาน/คลอง':
            candidates.append({'name': 'ข้าวหอมมะลิ', 'price': prices['ข้าวหอมมะลิ'], 'reason': 'น้ำสมบูรณ์ ดินอุ้มน้ำ ได้ผลผลิตข้าวเต็มเม็ด'})
            candidates.append({'name': 'ปาล์มน้ำมัน', 'price': 6, 'reason': 'ชอบดินชื้นแฉะและน้ำสม่ำเสมอ'})

    # --- กฎสำหรับดินร่วน ---
    elif soil == 'ดินร่วน':
        if temp < 28: # อากาศเย็น
            candidates.append({'name': 'สตรอว์เบอร์รี/ผักเมืองหนาว', 'price': 250, 'reason': 'ดินร่วนระบายน้ำดี + อากาศเย็น เหมาะกับพืชเมืองหนาวราคาแพง'})
            candidates.append({'name': 'เมล่อน', 'price': prices['เมล่อน'], 'reason': 'อากาศเย็นทำให้เมล่อนหวานกรอบ'})
        else: # อากาศร้อน
            candidates.append({'name': 'ทุเรียน', 'price': prices['ทุเรียน'], 'reason': 'ราชินีผลไม้ ชอบดินร่วนซุย ระบายน้ำดี'})
            candidates.append({'name': 'กล้วยหอม', 'price': prices['กล้วยหอม'], 'reason': 'ปลูกง่าย โตไว ในดินร่วน'})

    # --- กฎสำหรับดินทราย ---
    elif soil == 'ดินร่วนปนทราย':
        candidates.append({'name': 'มันสำปะหลัง', 'price': prices['มันสำปะหลัง'], 'reason': 'รากเดินดีในดินทราย ทนแล้ง'})
        candidates.append({'name': 'พริกขี้หนู', 'price': prices['พริกขี้หนู'], 'reason': 'ไม่ชอบน้ำขัง รากเน่าถ้าน้ำเยอะ'})
        if water == 'ระบบชลประทาน/คลอง':
            candidates.append({'name': 'ข้าวโพดเลี้ยงสัตว์', 'price': 9, 'reason': 'ต้องการน้ำพอสมควร แต่ดินต้องไม่แฉะ'})

    # การคัดเลือก (Selection)
    if not candidates:
        return {'name': 'หญ้าเนเปียร์', 'price': 1, 'reason': 'สภาพพื้นที่วิกฤต แนะนำพืชคลุมดินหรือพืชอาหารสัตว์'}, None
    
    # เลือกอันที่ราคาดีสุด
    best_crop = max(candidates, key=lambda x: x['price'])
    return best_crop, None

# ==========================================
# 4. CHATBOT LOGIC
# ==========================================
def simulated_ai_chat(user_msg, crop_context):
    msg = user_msg.lower()
    crop_name = crop_context['name'] if crop_context else "พืชทั่วไป"
    
    if any(word in msg for word in ['ปุ๋ย', 'ยา', 'ดิน', 'น้ำ', 'ราคา', 'โรค']):
        if 'ปุ๋ย' in msg:
            return f"💊 **ปุ๋ยสำหรับ {crop_name}:** แนะนำสูตรเสมอ (15-15-15) รองพื้น และเร่งผลผลิตด้วยสูตรตัวท้ายสูงครับ"
        elif 'โรค' in msg:
            return f"⚠️ **โรคระบาด:** {crop_name} ช่วงนี้ต้องระวังเชื้อราครับ แนะนำไตรโคเดอร์มาผสมน้ำฉีดพ่นช่วงเย็น"
        elif 'ราคา' in msg:
            return f"💰 **วิเคราะห์ราคา:** {crop_name} เป็นพืชเศรษฐกิจครับ แนวโน้มราคายังไปได้ดีถ้าคุณภาพถึงเกณฑ์ส่งออก"
        else:
            return f"เป็นคำถามที่ดีเกี่ยวกับ {crop_name} ครับ มีรายละเอียดเพิ่มเติมไหมครับ?"
    else:
        return "ขออภัยครับ ผมตอบได้เฉพาะเรื่องเทคนิคการเกษตรเท่านั้นครับ 🚜"

# ==========================================
# 5. USER INTERFACE
# ==========================================

st.title("🚜 AI Smart Farmer: ระบบเลือกพืชและวิเคราะห์พื้นที่")

# --- SIDEBAR: ส่วนเลือกข้อมูลเอง (แก้ใหม่ตามขอ) ---
st.sidebar.header("1. กำหนดค่าปัจจัยการผลิต")

# 1.1 ระบุพิกัด (มีผลต่ออากาศ)
user_location = st.sidebar.text_input("📍 ระบุจังหวัด/อำเภอ (มีผลต่ออากาศ)", "เชียงใหม่")

# 1.2 เลือกดินเอง (แก้จากแปลง A,B,C)
soil_type = st.sidebar.selectbox(
    "🟤 ลักษณะดินในพื้นที่",
    ("ดินร่วน", "ดินเหนียว", "ดินร่วนปนทราย")
)

# 1.3 เลือกน้ำเอง
water_source = st.sidebar.selectbox(
    "💧 แหล่งน้ำที่มี",
    ("ระบบชลประทาน/คลอง", "น้ำฝน (รอฤดูกาล)", "น้ำบาดาล")
)

st.sidebar.markdown("---")
st.sidebar.info("💡 **Tip:** ลองเปลี่ยนจังหวัดเป็น 'ภูเก็ต' หรือ 'กทม.' ค่าอากาศจะเปลี่ยนไป")

# --- MAIN SCREEN ---
col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("2. วิเคราะห์สภาพแวดล้อม")
    
    # ดึงค่าอากาศ (ที่เปลี่ยนตามชื่อจังหวัดแล้ว)
    weather = get_weather_data(user_location)
    
    st.metric("🌡️ อุณหภูมิ", f"{weather['temp']} °C", weather['condition'])
    st.metric("💧 ความชื้นสัมพัทธ์", f"{weather['humidity']} %")
    
    st.markdown("---")
    st.caption("ราคาตลาดกลางสินค้าเกษตร (บาท/กก.)")
    prices = get_market_prices()
    st.bar_chart(pd.DataFrame.from_dict(prices, orient='index', columns=['ราคา']))

with col2:
    st.subheader("3. AI ประมวลผลและแนะนำ")
    
    # ปุ่มกดประมวลผล
    if st.button("🚀 วิเคราะห์ความเหมาะสม", type="primary"):
        with st.spinner('กำลังวิเคราะห์โครงสร้างดินและสภาพอากาศ...'):
            time.sleep(1) # หน่วงเวลาเท่ๆ
            
            result, error = ai_recommendation_engine(soil_type, water_source, weather['temp'], prices)
            st.session_state.analysis_result = result
    
    # แสดงผล (ดึงจาก Memory)
    if st.session_state.analysis_result:
        res = st.session_state.analysis_result
        
        st.success(f"🏆 พืชที่เหมาะสมที่สุด: **{res['name']}**")
        st.info(f"📝 **เหตุผล AI:** {res['reason']}")
        st.warning(f"💵 **ราคาคาดการณ์:** {res['price']} บาท/กก.")
        
        # Timeline ปลูกพืช
        st.markdown("#### 📅 ปฏิทินการดูแลรักษา")
        c1, c2, c3 = st.columns(3)
        c1.error("ระยะ 1-30 วัน\n(เตรียมแปลง)")
        c2.warning("ระยะ 30-60 วัน\n(ใส่ปุ๋ย/กำจัดหญ้า)")
        c3.success("ระยะเก็บเกี่ยว\n(ตรวจสอบราคา)")

# --- CHATBOT SECTION ---
st.markdown("---")
st.subheader(f"💬 ปรึกษาผู้ช่วย AI (เกี่ยวกับ {st.session_state.analysis_result['name'] if st.session_state.analysis_result else 'การเกษตร'})")

# แสดงแชตเก่า
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# พิมพ์แชตใหม่
if prompt := st.chat_input("ถามปัญหาการปลูกได้เลยครับ..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)
    
    # AI ตอบ
    with st.chat_message("assistant"):
        with st.spinner("AI กำลังพิมพ์..."):
            time.sleep(1)
            response = simulated_ai_chat(prompt, st.session_state.analysis_result)
            st.write(response)
            st.session_state.messages.append({"role": "assistant", "content": response})