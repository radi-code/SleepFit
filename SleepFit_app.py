
#==========================================
# SleepFit_app 코드
#==========================================
# 1. 라이브러리 불러오기
import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats

# 2. 페이지 설정
st.set_page_config(
    page_title="SleepFit",
    page_icon="😴",
    layout='wide'    
)

# 3. 제목
st.title("😴 SleepFit")
st.caption("Sleep Well, Eat Smart, Live Better. 💚")

# 4. 데이터 불러오기
df=pd.read_csv("Sleep_Health.csv")

# 5. session_state 초기화
# 버튼을 눌러도 결과가 사라지지 않도록 저장 공간을 미리 만듦
if 'sleep_result' not in st.session_state:
    st.session_state.sleep_result = None
if 'health_result' not in st.session_state:
    st.session_state.health_result = None

# 데이터 확인용
# st.write("데이터 불러오기 성공!")
# st.dataframe(df.head())

#============================================
# Sidebar : 사용자 정보 입력
#============================================

st.sidebar.header("👤 내 정보 입력")

gender=st.sidebar.selectbox("성별", ['여성','남성'])
age=st.sidebar.slider('나이', 10, 80, 25 )
height=st.sidebar.number_input('키(cm)', value=160)
weight = st.sidebar.number_input("몸무게(kg)", value=50)

activity=st.sidebar.selectbox(
    '평소 활동 수준',
    ['대부분 앉아서 생활', '가끔 움직이는 편', '규칙적으로 운동하는 편', '하루 대부분 활동적']
)

# 사용자 BMI는 데이터 보기에서도 사용하기 위해 미리 계산
user_bmi = weight / ((height / 100) ** 2)

#===========================================
# Tabs
#===========================================
tab1, tab2, tab3, tab4 = st.tabs(
    ["😴 수면 점수", "🍽️ 건강 지표", "📊 데이터 보기", "🧪 통계 분석"]
)

# Tab1. 수면 점수 #
with tab1: 
    st.subheader('오늘의 수면 상태')

    sleep_time=st.selectbox('수면 시간', ['4시간 이하', '5~6시간', '7~8시간', '9시간 이상'])
    
    # KSS 입력: 낮을수록 졸림이 적음
    kss=st.selectbox('졸림 정도(KSS)', list(range(1,10)))
    
    # 스트레스 수준 입력
    stress=st.selectbox('스트레스 수준', ['매우 낮음', '낮음', '보통', '높음', '매우 높음'])
    
    # 버튼 클릭 시 수면 점수 계산
    if st.button('수면 점수 계산'):
        # 수면 시간 점수
        sleep_map = {"4시간 이하": 40, "5~6시간": 70, "7~8시간": 100, "9시간 이상": 90}
        stress_map = {"매우 낮음": 100, "낮음": 85, "보통": 70, "높음": 50, "매우 높음": 30}
        
        # KSS는 낮을수록 좋은 상태
        kss_score = 100 - (kss - 1) * 10

        # 최종 수면 점수
        score = round(sleep_map[sleep_time] * 0.5 + kss_score * 0.25 + stress_map[stress] * 0.25)

        # 점수별 상태 메시지
        if score >= 85:
            status = "Optimal"
            msg = "오늘 컨디션이 안정적입니다. 지금의 수면 루틴을 유지해보세요."
        elif score >= 70:
            status = "Balanced"
            msg = "전반적으로 양호하지만 스트레스 관리가 조금 더 필요합니다."
        elif score >= 55:
            status = "Needs Care"
            msg = "수면 리듬이 다소 불안정합니다. 오늘은 회복을 우선해보세요."
        else:
            status = "Low Recovery"
            msg = "회복도가 낮은 상태입니다. 충분한 수면과 휴식이 필요합니다."

        st.session_state.sleep_result = [score, status, msg]
        st.balloons()

    if st.session_state.sleep_result:
        score, status, msg = st.session_state.sleep_result
        col1, col2 = st.columns(2)

        col1.metric("Sleep Score", f"{score}/100")
        col1.progress(score / 100)

        col2.success(status)
        col2.write(msg)
       
# Taab2. 건강 지표 #
with tab2: 
    st.subheader('내 정보 기반 건강 지표')
    if st.button("건강 지표 계산"):
        # BMI 계산
        bmi = weight / ((height / 100) ** 2)

        if bmi < 18.5:
            bmi_status = "저체중"
        elif bmi < 25:
            bmi_status = "정상"
        elif bmi < 30:
            bmi_status = "과체중"
        else:
            bmi_status = "비만"

        # BMR 계산
        if gender == "남성":
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161

        # TDEE 계산
        factor = {
            "대부분 앉아서 생활": 1.2,
            "가끔 움직이는 편": 1.375,
            "규칙적으로 운동하는 편": 1.55,
            "하루 대부분 활동적": 1.725
        }

        tdee = bmr * factor[activity]

        # 건강 활동 가이드
        if bmi_status == "정상":
            guide = "지금 페이스를 유지하세요. 규칙적인 수면과 가벼운 활동만으로도 충분합니다."
        elif bmi_status == "과체중":
            guide = "작은 변화가 큰 결과를 만듭니다. 하루 30분 걷기부터 시작해보세요."
        elif bmi_status == "비만":
            guide = "무리한 제한보다 생활 습관 개선이 먼저입니다. 활동량을 조금씩 늘려보세요."
        else:
            guide = "균형 잡힌 식사와 근력운동으로 건강한 체력을 만들어보세요."

        st.session_state.health_result = [bmi, bmi_status, bmr, tdee, guide]

    if st.session_state.health_result:
        bmi, bmi_status, bmr, tdee, guide = st.session_state.health_result

        col1, col2, col3 = st.columns(3)
        col1.metric("BMI", f"{bmi:.1f}", bmi_status)
        col2.metric("기초대사량(BMR)", f"{bmr:.0f} kcal")
        col3.metric("하루 권장 칼로리(TDEE)", f"{tdee:.0f} kcal")

        st.info("💚 건강 활동 가이드")
        st.write(guide)

# Taab3. 데이터 보기 #
with tab3: 
    st.subheader('데이터 보기')
    
    st.dataframe(df.drop(columns=["Occupation"]).head())
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("평균 수면시간", f"{df['Sleep Duration'].mean():.1f}시간")
    col2.metric("평균 수면의 질", f"{df['Quality of Sleep'].mean():.1f}점")
    col3.metric("평균 스트레스", f"{df['Stress Level'].mean():.1f}점")
    col4.metric("대표 BMI 분류", df["BMI Category"].mode()[0])

    st.write("### 내 수면 시간 위치 보기")

    sleep_value = {
        "4시간 이하": 4,
        "5~6시간": 6,
        "7~8시간": 7.5,
        "9시간 이상": 9
    }

    fig, ax = plt.subplots()
    sns.histplot(data=df, x="Sleep Duration", kde=True, ax=ax)
    ax.axvline(sleep_value[sleep_time], color="red", linestyle="--")
  
    st.pyplot(fig)

    st.write("### BMI 그룹별 수면 시간")
    fig, ax = plt.subplots()
    sns.boxplot(data=df, x="BMI Category", y="Sleep Duration", ax=ax)
    st.pyplot(fig)

    st.write("### 상관관계 히트맵")
    corr = df[["Age", "Sleep Duration", "Quality of Sleep", "Stress Level"]].corr()

    fig, ax = plt.subplots()
    sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax)
    st.pyplot(fig)

# Taab4. 통계 분석 #   
with tab4: 
    st.subheader('통계 분석')
    
    # t-test
    st.write("### ① t-검정: 성별에 따른 수면시간 차이")
    male = df[df["Gender"] == "Male"]["Sleep Duration"]
    female = df[df["Gender"] == "Female"]["Sleep Duration"]

    t_value, p_value = stats.ttest_ind(male, female)

    st.write(f"t값: {t_value:.3f}")

    if p_value < 0.001:
        st.write("p값: < 0.001")
    else:
        st.write(f"p값: {p_value:.3f}")

    if p_value < 0.05:
        st.success("성별에 따른 수면시간 차이가 유의합니다.")
    else:
        st.warning("성별에 따른 수면시간 차이가 유의하지 않습니다.")

    # 카이제곱
    st.write("### ② 카이제곱 검정: BMI와 수면장애")
    cross = pd.crosstab(df["BMI Category"], df["Sleep Disorder"])
    chi2, p, dof, expected = stats.chi2_contingency(cross)

    st.dataframe(cross)
    st.write(f"카이제곱 값: {chi2:.3f}")
    if p < 0.001:
        st.write("p값: < 0.001")
    else:
        st.write(f"p값: {p:.3f}")

    if p < 0.05:
        st.success("BMI 분류와 수면장애 여부는 관련이 있는 것으로 보입니다.")
    else:
        st.warning("BMI 분류와 수면장애 여부의 관련성이 통계적으로 유의하지 않습니다.")

    # 상관분석
    st.write("### ③ 상관분석: 스트레스와 수면시간")
    corr, p_corr = stats.pearsonr(df["Stress Level"], df["Sleep Duration"])
    st.write(f"상관계수: {corr:.3f}")
    if p_corr < 0.001:
        st.write("p값: < 0.001")
    else:
        st.write(f"p값: {p_corr:.3f}")
        
    if corr < 0:
        st.write("스트레스가 높을수록 수면시간이 감소하는 경향이 있습니다.")
    else:
        st.write("스트레스가 높을수록 수면시간이 증가하는 경향이 있습니다.")

st.divider()
st.caption("💚 더 건강한 오늘을 위한 스마트 라이프 파트너, SleepFit")


