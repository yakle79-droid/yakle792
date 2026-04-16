import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import platform


# 한글 폰트 설정 함수
def set_korean_font():
    """운영체제에 맞는 한글 폰트를 설정한다."""
    system_name = platform.system()

    if system_name == "Windows":
        plt.rc("font", family="Malgun Gothic")
    elif system_name == "Darwin":
        plt.rc("font", family="AppleGothic")
    else:
        plt.rc("font", family="NanumGothic")

    plt.rcParams["axes.unicode_minus"] = False


# CSV 업로드 함수
def upload_csv():
    """CSV 파일을 업로드받아 DataFrame으로 반환한다."""
    uploaded_file = st.file_uploader("CSV 파일 업로드", type=["csv"])
    if uploaded_file is not None:
        return pd.read_csv(uploaded_file)
    return None


# 데이터 미리보기 함수
def preview_data(df):
    """원본 데이터의 첫 5행을 출력한다."""
    st.subheader("데이터 확인")
    st.dataframe(df.head())


# 축에 사용할 수치형 열 추출 함수
def get_plot_columns(df):
    """산점도 축에 사용할 수치형 열만 반환한다."""
    exclude_cols = ["전공", "학생ID"]
    return [
        col for col in df.columns
        if col not in exclude_cols and pd.api.types.is_numeric_dtype(df[col])
    ]


# 축 선택 함수
def select_axes(columns):
    """x축과 y축 열을 선택한다."""
    st.subheader("축 선택")
    x_col = st.selectbox("x축 선택", columns, index=0)
    y_col = st.selectbox("y축 선택", columns, index=1 if len(columns) > 1 else 0)
    return x_col, y_col


# 산점도 출력 함수
def draw_scatter_plot(df, x_col, y_col, show_regression):
    """전공별 색상을 다르게 한 산점도와 선택적 회귀선을 그린다."""
    st.subheader("그래프 시각화")

    fig, ax = plt.subplots(figsize=(8, 5))

    # 전공 기준 색상 구분 산점도
    sns.scatterplot(
        data=df,
        x=x_col,
        y=y_col,
        hue="전공",
        s=80,
        ax=ax
    )

    # 두 축이 숫자형일 때만 회귀선 표시
    if show_regression:
        if pd.api.types.is_numeric_dtype(df[x_col]) and pd.api.types.is_numeric_dtype(df[y_col]):
            sns.regplot(
                data=df,
                x=x_col,
                y=y_col,
                scatter=False,
                color="black",
                line_kws={"linewidth": 2},
                ax=ax
            )
        else:
            st.warning("추세선은 숫자형 데이터에만 표시할 수 있습니다.")

    ax.set_title(f"{x_col}과 {y_col}의 관계")
    ax.set_xlabel(x_col)
    ax.set_ylabel(y_col)
    ax.legend(title="전공")
    st.pyplot(fig)


# 메인 함수
def main():
    """앱의 전체 흐름을 구성한다."""
    st.title("산점도로 변수 간 관계를 분석")

    # 한글 깨짐 방지
    set_korean_font()

    # 1. CSV 파일 업로드
    df = upload_csv()

    if df is None:
        return

    # 2. 원본 데이터 미리보기
    preview_data(df)

    # 3. x축, y축으로 사용할 항목 선택
    plot_columns = get_plot_columns(df)

    if len(plot_columns) < 2:
        st.error("산점도에 사용할 수치형 열이 2개 이상 필요합니다.")
        return

    x_col, y_col = select_axes(plot_columns)

    # 4. 그래프 생성 옵션
    st.subheader("그래프 생성")
    show_regression = st.checkbox("추세선(회귀선) 표시")

    # 5. 버튼 클릭 시 그래프 출력
    if st.button("그래프 생성"):
        draw_scatter_plot(df, x_col, y_col, show_regression)


if __name__ == "__main__":
    main()