"""
地理视图图表组件
用于创建上海和深圳金融中心的地理位置可视化
"""

import plotly.graph_objects as go
import pandas as pd


def create_markets_map(sh_data, sz_data, sh_margin_data, sz_margin_data):
    """
    创建上海和深圳市场的地理对比地图
    
    Args:
        sh_data (pd.Series): 上海指数单日数据
        sz_data (pd.Series): 深圳指数单日数据
        sh_margin_data (pd.Series): 上海融资融券单日数据
        sz_margin_data (pd.Series): 深圳融资融券单日数据
        
    Returns:
        go.Figure: 地理位置图表
    """
    # 使用传入的单日数据
    sh_latest = sh_data
    sz_latest = sz_data
    sh_margin_latest = sh_margin_data
    sz_margin_latest = sz_margin_data
    
    # 计算涨跌幅
    sh_change = ((sh_latest['close'] - sh_latest['open']) / sh_latest['open']) * 100
    sz_change = ((sz_latest['close'] - sz_latest['open']) / sz_latest['open']) * 100
    
    # 上海和深圳的经纬度
    locations = {
        'Shanghai': {'lat': 31.2304, 'lon': 121.4737},
        'Shenzhen': {'lat': 22.5431, 'lon': 114.0579}
    }
    
    # 准备地图数据
    cities = ['Shanghai', 'Shenzhen']
    lats = [locations['Shanghai']['lat'], locations['Shenzhen']['lat']]
    lons = [locations['Shanghai']['lon'], locations['Shenzhen']['lon']]
    
    # 市场数据
    closing_prices = [sh_latest['close'], sz_latest['close']]
    price_changes = [sh_change, sz_change]
    volumes = [sh_latest['vol'], sz_latest['vol']]
    amounts = [sh_latest['amount'], sz_latest['amount']]
    margin_balances = [sh_margin_latest['margin_balance'], sz_margin_latest['margin_balance']]
    
    # 根据涨跌幅确定颜色
    colors = ['green' if change >= 0 else 'red' for change in price_changes]
    
    # 创建悬停文本
    hover_texts = []
    for i, city in enumerate(cities):
        market_name = "Shanghai Stock Exchange" if city == "Shanghai" else "Shenzhen Stock Exchange"
        text = f"<b>{market_name}</b><br>" \
               f"City: {city}<br>" \
               f"Closing Price: {closing_prices[i]:,.2f}<br>" \
               f"Price Change: {price_changes[i]:+.2f}%<br>" \
               f"Volume: {volumes[i]:,.0f}<br>" \
               f"Amount: {amounts[i]:,.2f}<br>" \
               f"Margin Balance: {margin_balances[i]:,.2f}"
        hover_texts.append(text)
    
    # 创建散点图（在地图上）
    fig = go.Figure()
    
    fig.add_trace(go.Scattergeo(
        lon=lons,
        lat=lats,
        text=cities,
        mode='markers+text',
        marker=dict(
            size=[vol / 10000000 for vol in volumes],  # 根据成交量调整点的大小
            color=colors,
            line=dict(width=2, color='white'),
            sizemode='diameter',
            opacity=0.8
        ),
        textposition="top center",
        textfont=dict(size=14, color='black', family='Arial Black'),
        hovertext=hover_texts,
        hoverinfo='text',
        name='Stock Markets'
    ))
    
    # 更新地图布局
    fig.update_geos(
        scope='asia',
        center=dict(lat=28, lon=115),
        projection_type='natural earth',
        showcountries=True,
        countrycolor='lightgray',
        showcoastlines=True,
        coastlinecolor='gray',
        showland=True,
        landcolor='rgb(243, 243, 243)',
        showocean=True,
        oceancolor='rgb(204, 229, 255)',
        showlakes=True,
        lakecolor='rgb(204, 229, 255)',
        showrivers=True,
        rivercolor='rgb(204, 229, 255)',
    )
    
    fig.update_layout(
        title={
            'text': 'Shanghai vs Shenzhen: Financial Centers Comparison',
            'x': 0.5,
            'xanchor': 'center',
            'font': {'size': 20, 'color': '#2c3e50', 'family': 'Arial Black'}
        },
        height=600,
        margin=dict(l=0, r=0, t=80, b=0),
        geo=dict(
            projection_scale=3.5,
        ),
        showlegend=False
    )
    
    return fig


def create_market_comparison_bars(sh_data, sz_data):
    """
    创建上海和深圳市场的对比柱状图
    
    Args:
        sh_data (pd.Series): 上海指数单日数据
        sz_data (pd.Series): 深圳指数单日数据
        
    Returns:
        go.Figure: 对比柱状图
    """
    # 使用传入的单日数据
    sh_latest = sh_data
    sz_latest = sz_data
    
    # 计算涨跌幅
    sh_change = ((sh_latest['close'] - sh_latest['open']) / sh_latest['open']) * 100
    sz_change = ((sz_latest['close'] - sz_latest['open']) / sz_latest['open']) * 100
    
    # 准备数据
    metrics = ['Closing Price', 'Price Change (%)', 'Volume (M)', 'Amount (B)']
    shanghai = [
        sh_latest['close'],
        sh_change,
        sh_latest['vol'] / 1000000,
        sh_latest['amount'] / 1000000000
    ]
    shenzhen = [
        sz_latest['close'],
        sz_change,
        sz_latest['vol'] / 1000000,
        sz_latest['amount'] / 1000000000
    ]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Shanghai',
        x=metrics,
        y=shanghai,
        marker_color='rgb(55, 83, 109)',
        text=[f'{val:.2f}' for val in shanghai],
        textposition='outside'
    ))
    
    fig.add_trace(go.Bar(
        name='Shenzhen',
        x=metrics,
        y=shenzhen,
        marker_color='rgb(26, 118, 255)',
        text=[f'{val:.2f}' for val in shenzhen],
        textposition='outside'
    ))
    
    fig.update_layout(
        title='Market Metrics Comparison',
        xaxis_title='Metrics',
        yaxis_title='Value',
        barmode='group',
        height=400,
        hovermode='x unified',
        template='plotly_white'
    )
    
    return fig


def create_regional_performance_pie(sh_data, sz_data):
    """
    创建市场成交额占比饼图
    
    Args:
        sh_data (pd.Series): 上海指数单日数据
        sz_data (pd.Series): 深圳指数单日数据
        
    Returns:
        go.Figure: 饼图
    """
    # 使用传入的单日数据
    sh_latest = sh_data
    sz_latest = sz_data
    
    total_amount = sh_latest['amount'] + sz_latest['amount']
    sh_percentage = (sh_latest['amount'] / total_amount) * 100
    sz_percentage = (sz_latest['amount'] / total_amount) * 100
    
    fig = go.Figure(data=[go.Pie(
        labels=['Shanghai', 'Shenzhen'],
        values=[sh_latest['amount'], sz_latest['amount']],
        hole=0.3,
        marker=dict(colors=['rgb(55, 83, 109)', 'rgb(26, 118, 255)']),
        text=[f'{sh_percentage:.1f}%', f'{sz_percentage:.1f}%'],
        textposition='inside',
        textfont=dict(size=16, color='white'),
        hovertemplate='<b>%{label}</b><br>Amount: %{value:,.2f}<br>Percentage: %{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title='Trading Amount Distribution',
        height=400,
        template='plotly_white',
        showlegend=True,
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=-0.1,
            xanchor='center',
            x=0.5
        )
    )
    
    return fig
