"""
地理视图页面
展示上海和深圳金融中心的地理位置和市场对比
"""

from dash import html, dcc, callback, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd

from src.utils.clean_data import load_cleaned_data
from src.components.geographical_charts import (
    create_markets_map,
    create_market_comparison_bars,
    create_regional_performance_pie
)


def create_geographical_view_page():
    """
    创建地理视图页面布局
    
    Returns:
        html.Div: 页面布局
    """
    # 加载数据
    data = load_cleaned_data()
    sh_index = data['sh_index']
    sz_index = data['sz_index']
    sh_margin = data['sh_margin']
    sz_margin = data['sz_margin']
    
    # 获取日期范围（找到两个市场都有数据的日期）
    common_dates = sorted(set(sh_index['date'].dt.date) & set(sz_index['date'].dt.date))
    min_date = min(common_dates)
    max_date = max(common_dates)
    
    # 获取最新交易日期
    latest_date = max_date
    
    # 创建初始图表（使用最新日期的数据）
    sh_latest = sh_index[sh_index['date'].dt.date == latest_date].iloc[-1]
    sz_latest = sz_index[sz_index['date'].dt.date == latest_date].iloc[-1]
    
    # 获取对应日期的融资融券数据
    sh_margin_latest = sh_margin[sh_margin['date'].dt.date == latest_date]
    sz_margin_latest = sz_margin[sz_margin['date'].dt.date == latest_date]
    
    # 如果融资融券数据不存在该日期，使用最接近的日期
    if sh_margin_latest.empty:
        sh_margin_latest = sh_margin[sh_margin['date'] <= pd.Timestamp(latest_date)].iloc[-1:] if not sh_margin[sh_margin['date'] <= pd.Timestamp(latest_date)].empty else sh_margin.iloc[-1:]
    if sz_margin_latest.empty:
        sz_margin_latest = sz_margin[sz_margin['date'] <= pd.Timestamp(latest_date)].iloc[-1:] if not sz_margin[sz_margin['date'] <= pd.Timestamp(latest_date)].empty else sz_margin.iloc[-1:]
    
    map_fig = create_markets_map(
        sh_latest, sz_latest,
        sh_margin_latest.iloc[-1] if not sh_margin_latest.empty else sh_margin.iloc[-1],
        sz_margin_latest.iloc[-1] if not sz_margin_latest.empty else sz_margin.iloc[-1]
    )
    comparison_fig = create_market_comparison_bars(sh_latest, sz_latest)
    pie_fig = create_regional_performance_pie(sh_latest, sz_latest)
    
    # 计算统计数据
    sh_change = ((sh_latest['close'] - sh_latest['open']) / sh_latest['open']) * 100
    sz_change = ((sz_latest['close'] - sz_latest['open']) / sz_latest['open']) * 100
    
    # 页面布局
    layout = dbc.Container([
        # 页面标题
        dbc.Row([
            dbc.Col([
                html.H1(
                    "Geographic View: Financial Centers of China",
                    className="text-center mb-4 mt-4",
                    style={'color': '#2c3e50', 'fontWeight': 'bold'}
                ),
                html.P(
                    f"Latest Trading Date: {latest_date}",
                    className="text-center text-muted mb-4",
                    style={'fontSize': '18px'}
                ),
            ], width=12)
        ]),
        
        # 日期选择器
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("Select Trading Date", className="card-title mb-3"),
                        dcc.DatePickerSingle(
                            id='geo-date-picker',
                            min_date_allowed=min_date,
                            max_date_allowed=max_date,
                            initial_visible_month=max_date,
                            date=max_date,
                            display_format='YYYY-MM-DD',
                            style={'width': '100%'}
                        ),
                        html.Small(
                            f"Available date range: {min_date} to {max_date}",
                            className="text-muted d-block mt-2"
                        )
                    ])
                ], className="mb-4", color="primary", outline=True)
            ], width=12)
        ]),
        
        # 简介卡片
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5("About This View", className="card-title"),
                        html.P(
                            "This page visualizes the geographic locations of China's two major financial centers: "
                            "Shanghai and Shenzhen. The interactive map displays real-time market performance metrics, "
                            "including trading volume, price changes, and margin trading balances for both stock exchanges.",
                            className="card-text"
                        ),
                    ])
                ], className="mb-4", color="light")
            ], width=12)
        ]),
        
        # 市场概览卡片
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Shanghai Stock Exchange", className="mb-0")),
                    dbc.CardBody([
                        html.H3(f"{sh_latest['close']:,.2f}", className="text-primary", id='geo-sh-price'),
                        html.P([
                            html.Span(
                                f"{sh_change:+.2f}%",
                                style={
                                    'color': 'green' if sh_change >= 0 else 'red',
                                    'fontSize': '20px',
                                    'fontWeight': 'bold'
                                },
                                id='geo-sh-change'
                            ),
                            html.Br(),
                            html.Small(f"Volume: {sh_latest['vol']:,.0f}", className="text-muted", id='geo-sh-volume')
                        ])
                    ])
                ], className="mb-4", style={'borderLeft': '5px solid rgb(55, 83, 109)'})
            ], width=12, lg=6),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Shenzhen Stock Exchange", className="mb-0")),
                    dbc.CardBody([
                        html.H3(f"{sz_latest['close']:,.2f}", className="text-primary", id='geo-sz-price'),
                        html.P([
                            html.Span(
                                f"{sz_change:+.2f}%",
                                style={
                                    'color': 'green' if sz_change >= 0 else 'red',
                                    'fontSize': '20px',
                                    'fontWeight': 'bold'
                                },
                                id='geo-sz-change'
                            ),
                            html.Br(),
                            html.Small(f"Volume: {sz_latest['vol']:,.0f}", className="text-muted", id='geo-sz-volume')
                        ])
                    ])
                ], className="mb-4", style={'borderLeft': '5px solid rgb(26, 118, 255)'})
            ], width=12, lg=6),
        ]),
        
        # 地理位置地图
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Interactive Geographic Map", className="mb-0")),
                    dbc.CardBody([
                        html.P(
                            "Hover over the markers to see detailed market information. "
                            "Marker size represents trading volume, and color indicates price movement.",
                            className="text-muted mb-3"
                        ),
                        dcc.Graph(figure=map_fig, config={'displayModeBar': False}, id='geo-map')
                    ])
                ], className="mb-4")
            ], width=12)
        ]),
        
        # 对比图表
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(figure=comparison_fig, config={'displayModeBar': False}, id='geo-comparison')
                    ])
                ], className="mb-4")
            ], width=12, lg=8),
            
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(figure=pie_fig, config={'displayModeBar': False}, id='geo-pie')
                    ])
                ], className="mb-4")
            ], width=12, lg=4),
        ]),
        
        # 见解和分析
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader(html.H5("Key Insights", className="mb-0")),
                    dbc.CardBody([
                        html.Div(id='geo-insights', children=[
                            html.Ul([
                                html.Li([
                                    html.Strong("Geographic Distribution: "),
                                    "Shanghai (Eastern China) and Shenzhen (Southern China) represent the two major financial hubs, "
                                    "reflecting China's coastal economic development strategy."
                                ]),
                                html.Li([
                                    html.Strong("Market Comparison: "),
                                    f"As of {latest_date}, Shanghai's index closed at {sh_latest['close']:,.2f} "
                                    f"({'up' if sh_change >= 0 else 'down'} {abs(sh_change):.2f}%), "
                                    f"while Shenzhen's index closed at {sz_latest['close']:,.2f} "
                                    f"({'up' if sz_change >= 0 else 'down'} {abs(sz_change):.2f}%)."
                                ]),
                                html.Li([
                                    html.Strong("Trading Activity: "),
                                    "The relative size of the markers on the map indicates the trading volume, "
                                    "providing a visual representation of market liquidity and investor activity in each region."
                                ]),
                            ])
                        ])
                    ])
                ], className="mb-4", color="info", outline=True)
            ], width=12)
        ]),
        
    ], fluid=True)
    
    return layout


def register_geographical_callbacks(app):
    """
    注册地理视图页面的回调函数
    
    Args:
        app: Dash 应用实例
    """
    @app.callback(
        [
            Output('geo-map', 'figure'),
            Output('geo-comparison', 'figure'),
            Output('geo-pie', 'figure'),
            Output('geo-sh-price', 'children'),
            Output('geo-sh-change', 'children'),
            Output('geo-sh-change', 'style'),
            Output('geo-sh-volume', 'children'),
            Output('geo-sz-price', 'children'),
            Output('geo-sz-change', 'children'),
            Output('geo-sz-change', 'style'),
            Output('geo-sz-volume', 'children'),
            Output('geo-insights', 'children'),
        ],
        [Input('geo-date-picker', 'date')]
    )
    def update_geographical_view(selected_date):
        """
        根据选择的日期更新地理视图
        
        Args:
            selected_date (str): 选择的日期
            
        Returns:
            tuple: 更新后的图表和数据
        """
        # 加载数据
        data = load_cleaned_data()
        sh_index = data['sh_index']
        sz_index = data['sz_index']
        sh_margin = data['sh_margin']
        sz_margin = data['sz_margin']
        
        # 转换选择的日期
        selected_date = pd.to_datetime(selected_date).date()
        
        # 获取选定日期的数据
        sh_data = sh_index[sh_index['date'].dt.date == selected_date]
        sz_data = sz_index[sz_index['date'].dt.date == selected_date]
        
        # 如果选定日期没有数据，使用最接近的前一个交易日
        if sh_data.empty:
            sh_data = sh_index[sh_index['date'] <= pd.Timestamp(selected_date)]
            if not sh_data.empty:
                sh_data = sh_data.iloc[-1:]
                selected_date = sh_data.iloc[-1]['date'].date()
            else:
                sh_data = sh_index.iloc[-1:]
                selected_date = sh_data.iloc[-1]['date'].date()
        
        if sz_data.empty:
            sz_data = sz_index[sz_index['date'] <= pd.Timestamp(selected_date)]
            if not sz_data.empty:
                sz_data = sz_data.iloc[-1:]
            else:
                sz_data = sz_index.iloc[-1:]
        
        sh_latest = sh_data.iloc[-1]
        sz_latest = sz_data.iloc[-1]
        
        # 获取对应日期的融资融券数据
        sh_margin_data = sh_margin[sh_margin['date'].dt.date == selected_date]
        sz_margin_data = sz_margin[sz_margin['date'].dt.date == selected_date]
        
        # 如果融资融券数据不存在该日期，使用最接近的日期
        if sh_margin_data.empty:
            sh_margin_data = sh_margin[sh_margin['date'] <= pd.Timestamp(selected_date)]
            if not sh_margin_data.empty:
                sh_margin_data = sh_margin_data.iloc[-1:]
            else:
                sh_margin_data = sh_margin.iloc[-1:]
        
        if sz_margin_data.empty:
            sz_margin_data = sz_margin[sz_margin['date'] <= pd.Timestamp(selected_date)]
            if not sz_margin_data.empty:
                sz_margin_data = sz_margin_data.iloc[-1:]
            else:
                sz_margin_data = sz_margin.iloc[-1:]
        
        sh_margin_latest = sh_margin_data.iloc[-1]
        sz_margin_latest = sz_margin_data.iloc[-1]
        
        # 计算涨跌幅
        sh_change = ((sh_latest['close'] - sh_latest['open']) / sh_latest['open']) * 100
        sz_change = ((sz_latest['close'] - sz_latest['open']) / sz_latest['open']) * 100
        
        # 创建图表
        map_fig = create_markets_map(sh_latest, sz_latest, sh_margin_latest, sz_margin_latest)
        comparison_fig = create_market_comparison_bars(sh_latest, sz_latest)
        pie_fig = create_regional_performance_pie(sh_latest, sz_latest)
        
        # 更新上海数据
        sh_price = f"{sh_latest['close']:,.2f}"
        sh_change_text = f"{sh_change:+.2f}%"
        sh_change_style = {
            'color': 'green' if sh_change >= 0 else 'red',
            'fontSize': '20px',
            'fontWeight': 'bold'
        }
        sh_volume = f"Volume: {sh_latest['vol']:,.0f}"
        
        # 更新深圳数据
        sz_price = f"{sz_latest['close']:,.2f}"
        sz_change_text = f"{sz_change:+.2f}%"
        sz_change_style = {
            'color': 'green' if sz_change >= 0 else 'red',
            'fontSize': '20px',
            'fontWeight': 'bold'
        }
        sz_volume = f"Volume: {sz_latest['vol']:,.0f}"
        
        # 更新见解
        insights = html.Ul([
            html.Li([
                html.Strong("Geographic Distribution: "),
                "Shanghai (Eastern China) and Shenzhen (Southern China) represent the two major financial hubs, "
                "reflecting China's coastal economic development strategy."
            ]),
            html.Li([
                html.Strong("Market Comparison: "),
                f"As of {selected_date}, Shanghai's index closed at {sh_latest['close']:,.2f} "
                f"({'up' if sh_change >= 0 else 'down'} {abs(sh_change):.2f}%), "
                f"while Shenzhen's index closed at {sz_latest['close']:,.2f} "
                f"({'up' if sz_change >= 0 else 'down'} {abs(sz_change):.2f}%)."
            ]),
            html.Li([
                html.Strong("Trading Activity: "),
                "The relative size of the markers on the map indicates the trading volume, "
                "providing a visual representation of market liquidity and investor activity in each region."
            ]),
        ])
        
        return (
            map_fig, comparison_fig, pie_fig,
            sh_price, sh_change_text, sh_change_style, sh_volume,
            sz_price, sz_change_text, sz_change_style, sz_volume,
            insights
        )

