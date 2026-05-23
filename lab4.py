import streamlit as st
import pandas as pd
import plotly.express as px

# ตั้งค่าหน้าตาของโปรแกรมเบื้องต้น ให้เป็นแบบเปิดกว้าง (Wide)
st.set_page_config(page_title="Construction Product Evaluation Dashboard", layout="wide", page_icon="🏗️")

st.title("🏗️ Dashboard สรุปข้อมูลการประเมินสินค้าก่อสร้าง")
st.write("เครื่องมือวิเคราะห์ความคิดเห็นและข้อมูลเชิงลึกของผู้บริโภคแยกตามรายสินค้า")

# --- ส่วนของการอัปโหลดไฟล์ ---
st.sidebar.header("📁 อัปโหลดข้อมูล")
uploaded_file = st.sidebar.file_uploader("อัปโหลดไฟล์ข้อมูลสินค้า (.csv)", type=["csv"])

# ตรวจสอบว่ามีการอัปโหลดไฟล์หรือยัง
if uploaded_file is not None:
    try:
        # อ่านไฟล์ CSV
        df = pd.read_csv(uploaded_file)

        # ตรวจสอบโครงสร้างคอลัมน์ตามที่ระบุในเงื่อนไข
        required_cols = ['รหัสสินค้า', 'ชื่อสินค้า', 'ระดับคุณภาพสินค้า', 'คำติชม', 'เพศ', 'อายุ']
        if not all(col in df.columns for col in required_cols):
            st.error(
                f"❌ โครงสร้างไฟล์ไม่ถูกต้อง! กรุณาตรวจสอบให้มั่นใจว่าไฟล์มีคอลัมน์ครบถ้วนดังนี้: {', '.join(required_cols)}")
        else:
            st.success("✅ อัปโหลดและประมวลผลข้อมูลสำเร็จ!")

            # แสดงข้อมูลภาพรวมทั้งหมดแบบย่อก่อน
            with st.expander("🔍 ดูตารางข้อมูลทั้งหมดที่อัปโหลด"):
                st.dataframe(df)

            st.markdown("---")

            # --- ส่วนการเลือกสินค้า ---
            # รวม 'รหัสสินค้า' และ 'ชื่อสินค้า' เข้าด้วยกันเพื่อให้ง่ายต่อการค้นหาและเลือกซื้อ
            df['product_display'] = df['รหัสสินค้า'] + " - " + df['ชื่อสินค้า']
            product_list = sorted(df['product_display'].unique())

            selected_product = st.selectbox(
                "🔍 เลือกรหัสสินค้า หรือ รายการสินค้าที่คุณต้องการตรวจสอบ:",
                options=product_list
            )

            # กรองข้อมูลตามสินค้าที่เลือก
            filtered_df = df[df['product_display'] == selected_product]

            # --- ส่วนการคำนวณทางสถิติ ---
            # 1. ค่าเฉลี่ยคะแนนประเมิน
            avg_rating = filtered_df['ระดับคุณภาพสินค้า'].mean()
            # 2. อายุเฉลี่ยของผู้ซื้อ
            avg_age = filtered_df['อายุ'].mean()
            # 3. คำนวณร้อยละสัดส่วนเพศ
            gender_counts = filtered_df['เพศ'].value_counts(normalize=True) * 100
            male_pct = gender_counts.get('ชาย', 0.0)
            female_pct = gender_counts.get('หญิง', 0.0)

            # --- ส่วนแสดงผล KPI Cards ---
            st.subheader(f"📊 สรุปผลการประเมินของ: {selected_product}")

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(label="⭐ คุณภาพสินค้าเฉลี่ย", value=f"{avg_rating:.2f} / 5")
            with col2:
                st.metric(label="🎂 อายุเฉลี่ยของลูกค้า", value=f"{avg_age:.1f} ปี")
            with col3:
                st.metric(label="🙋‍♂️ สัดส่วนเพศชาย (ร้อยละ)", value=f"{male_pct:.1f}%")
            with col4:
                st.metric(label="🙋‍♀️ สัดส่วนเพศหญิง (ร้อยละ)", value=f"{female_pct:.1f}%")

            st.markdown("---")

            # --- ส่วนแสดงกราฟสัดส่วนและคำติชม ---
            left_col, right_col = st.columns([1, 1])

            with left_col:
                st.subheader("🍕 กราฟแสดงสัดส่วนเพศของลูกค้า")
                gender_df = filtered_df['เพศ'].value_counts().reset_index()
                gender_df.columns = ['เพศ', 'จำนวนผู้ซื้อ']

                # สร้างแผนภูมิวงกลมด้วย Plotly
                fig = px.pie(
                    gender_df,
                    values='จำนวนผู้ซื้อ',
                    names='เพศ',
                    hole=0.4,
                    color='เพศ',
                    color_discrete_map={'ชาย': '#2bc0d3', 'หญิง': '#ff6b8b'}
                )
                fig.update_layout(margin=dict(t=20, b=20, l=20, r=20))
                st.plotly_chart(fig, use_container_width=True)

            with right_col:
                st.subheader("💬 เสียงจากลูกค้า (คำติชม)")
                feedbacks = filtered_df['คำติชม'].dropna().tolist()

                if feedbacks:
                    # แสดงคำรีวิวทีละข้อความ
                    for idx, comment in enumerate(feedbacks, 1):
                        st.markdown(f"> **ความคิดเห็นที่ {idx}:** {comment}")
                else:
                    st.info("ไม่มีคำติชมสำหรับสินค้ารายการนี้ในระบบ")

            # แสดงตารางเฉพาะรายการสินค้านั้นๆ ด้านล่างสุด
            with st.expander("📋 ดูรายการประเมินดิบของสินค้านี้"):
                st.dataframe(filtered_df[['รหัสสินค้า', 'ชื่อสินค้า', 'ระดับคุณภาพสินค้า', 'คำติชม', 'เพศ', 'อายุ']])

    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการประมวลผลไฟล์: {e}")

else:
    # ข้อความต้อนรับตอนที่ยังไม่ได้อัปโหลดไฟล์
    st.info(
        "💡 ยินดีต้อนรับ! กรุณาอัปโหลดไฟล์สรุปข้อมูล (.csv) ที่แถบเมนูด้านซ้ายเพื่อเริ่มต้นเปิดใช้งานระบบวิเคราะห์ Dashboard")

    # คำแนะนำจำลองโครงสร้างไฟล์สำหรับผู้ใช้
    st.subheader("📋 ตัวอย่างโครงสร้างไฟล์ .csv ที่ระบบรองรับ")
    example_data = {
        'รหัสสินค้า': ['CM033', 'CM034'],
        'ชื่อสินค้า': ['ตาข่ายเหล็ก', 'ลวดผูกเหล็ก'],
        'ระดับคุณภาพสินค้า': [4, 2],
        'คำติชม': ['แข็งแรง ทนทาน', 'คุณภาพต่ำ ขาดง่าย'],
        'เพศ': ['ชาย', 'หญิง'],
        'อายุ': [45, 33]
    }
    st.table(pd.DataFrame(example_data))