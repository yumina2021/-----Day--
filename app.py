import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots


st.set_page_config(page_title="リアルタイム株価トラッカー", layout="wide")


def init_session():
    if 'watchlist' not in st.session_state:
        st.session_state['watchlist'] = []
    if 'ticker' not in st.session_state:
        st.session_state['ticker'] = ''


@st.cache_data(ttl=60)
def fetch_history(ticker: str, period: str, interval: str) -> pd.DataFrame:
    t = yf.Ticker(ticker)
    df = t.history(period=period, interval=interval, auto_adjust=False, actions=False)
    if df is None or df.empty:
        return pd.DataFrame()
    df.index = pd.to_datetime(df.index)
    return df


@st.cache_data(ttl=60)
def fetch_info(ticker: str) -> dict:
    t = yf.Ticker(ticker)
    try:
        info = t.info
    except Exception:
        info = {}
    return info or {}


def compute_mas(df: pd.DataFrame):
    if df.empty:
        return df
    df['MA5'] = df['Close'].rolling(window=5).mean()
    df['MA20'] = df['Close'].rolling(window=20).mean()
    df['MA60'] = df['Close'].rolling(window=60).mean()
    return df


def build_chart(df: pd.DataFrame, ticker: str):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.7, 0.3], vertical_spacing=0.03)
    fig.add_trace(
        go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'], name='価格'),
        row=1, col=1
    )
    # 移動平均線
    for ma, color in [('MA5', 'cyan'), ('MA20', 'orange'), ('MA60', 'magenta')]:
        if ma in df.columns:
            fig.add_trace(go.Scatter(x=df.index, y=df[ma], mode='lines', line=dict(color=color, width=1.5), name=ma), row=1, col=1)

    # 出来高
    fig.add_trace(go.Bar(x=df.index, y=df['Volume'], name='出来高', marker_color='lightblue'), row=2, col=1)

    fig.update(layout_xaxis_rangeslider_visible=False)
    fig.update_layout(template='plotly_dark', showlegend=True, margin=dict(l=10, r=10, t=40, b=20))
    fig.update_yaxes(title_text='価格', row=1, col=1)
    fig.update_yaxes(title_text='出来高', row=2, col=1)
    return fig


def format_basic_info(info: dict) -> dict:
    per = info.get('trailingPE') or info.get('forwardPE') or None
    pbr = info.get('priceToBook') or None
    div_yield = info.get('dividendYield') or None
    if div_yield is not None:
        try:
            div_yield = float(div_yield) * 100
        except Exception:
            pass
    return {'PER': per, 'PBR': pbr, '配当利回り(%)': div_yield}


def main():
    init_session()

    # ヘッダー
    st.title('リアルタイム株価トラッカー')
    st.markdown('ダークテーマ — Yahoo Finance（日本株含む）対応')

    left, right = st.columns([3, 1])

    with left:
        # 入力UI
        ticker = st.text_input('銘柄コード（例: 7203.T, AAPL, TSLA）', value=st.session_state.get('ticker', '7203.T'), key='ticker_input')

        period_label = st.selectbox('期間選択', ['1日', '1週間', '1ヶ月', '3ヶ月', 'YTD'], index=1)

        period_map = {'1日': '1d', '1週間': '5d', '1ヶ月': '1mo', '3ヶ月': '3mo', 'YTD': 'ytd'}
        interval_map = {'1d': '1m', '5d': '5m', '1mo': '60m', '3mo': '1d', 'ytd': '1d'}

        yf_period = period_map[period_label]
        yf_interval = interval_map[yf_period]

        update_btn, save_btn = st.columns(2)
        with update_btn:
            refresh = st.button('更新')
        with save_btn:
            save = st.button('ウォッチリストに保存')

        # 保存処理
        if save and ticker:
            if ticker not in st.session_state['watchlist']:
                st.session_state['watchlist'].append(ticker)
                st.success(f'{ticker} をウォッチリストに追加しました')

        if ticker:
            try:
                info = fetch_info(ticker)
                df = fetch_history(ticker, yf_period, yf_interval)
                if df.empty:
                    st.error('データが取得できませんでした。銘柄コードを確認してください。')
                else:
                    df = compute_mas(df)

                    # 現在価格情報
                    last_row = df.iloc[-1]
                    prev_close = df['Close'].iloc[-2] if len(df) >= 2 else last_row['Close']
                    current_price = last_row['Close']
                    change = current_price - prev_close
                    change_pct = (change / prev_close) * 100 if prev_close else 0

                    st.metric(label=f'{ticker} 現在価格', value=f'{current_price:.2f}', delta=f'{change:.2f} ({change_pct:.2f}%)')

                    # 基本情報表示
                    basic = format_basic_info(info)
                    col1, col2, col3 = st.columns(3)
                    col1.metric('PER', f"{basic['PER']:.2f}" if basic['PER'] else 'N/A')
                    col2.metric('PBR', f"{basic['PBR']:.2f}" if basic['PBR'] else 'N/A')
                    col3.metric('配当利回り(%)', f"{basic['配当利回り(%)']:.2f}" if basic['配当利回り(%)'] else 'N/A')

                    # プロット
                    fig = build_chart(df, ticker)
                    st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                st.error('データ取得中にエラーが発生しました: ' + str(e))

    with right:
        st.subheader('ウォッチリスト')
        if len(st.session_state['watchlist']) == 0:
            st.info('ウォッチリストは空です。銘柄を保存してください。')
        else:
            for s in st.session_state['watchlist']:
                if st.button(s):
                    st.session_state['ticker'] = s
                    st.experimental_rerun()

        st.markdown('---')
        st.subheader('注意')
        st.write('・データは yfinance を使用しています。日本株は `.T` を付けてください（例: 7203.T）。')
        st.write('・短期の分足データは取得制限がある場合があります。')


if __name__ == '__main__':
    main()
