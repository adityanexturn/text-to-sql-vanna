"""
Enhanced Plotly chart generation with multiple chart types.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import Optional

def generate_plot(df: pd.DataFrame, chart_type: str = "auto") -> Optional[go.Figure]:
    """
    Analyzes the DataFrame and returns a relevant Plotly figure.
    
    Args:
        df: DataFrame with query results
        chart_type: Type of chart ("auto", "bar", "line", "pie", "scatter", "histogram")
        
    Returns:
        Plotly figure or None
    """
    if df is None or df.empty:
        return None

    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    date_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
    
    # Try to detect date columns from string columns
    for col in categorical_cols:
        if 'date' in col.lower() or 'time' in col.lower():
            try:
                df[col] = pd.to_datetime(df[col])
                date_cols.append(col)
                categorical_cols.remove(col)
            except:
                pass
    
    if chart_type == "auto":
        return _auto_select_chart(df, numeric_cols, categorical_cols, date_cols)
    elif chart_type == "bar":
        return _create_bar_chart(df, numeric_cols, categorical_cols)
    elif chart_type == "line":
        return _create_line_chart(df, numeric_cols, categorical_cols, date_cols)
    elif chart_type == "pie":
        return _create_pie_chart(df, numeric_cols, categorical_cols)
    elif chart_type == "scatter":
        return _create_scatter_chart(df, numeric_cols, categorical_cols)
    elif chart_type == "histogram":
        return _create_histogram(df, numeric_cols)
    else:
        return _auto_select_chart(df, numeric_cols, categorical_cols, date_cols)

def _auto_select_chart(df, numeric_cols, categorical_cols, date_cols):
    """Automatically select the best chart type."""
    
    # Case 1: Time series data (date + numeric)
    if date_cols and numeric_cols:
        return _create_line_chart(df, numeric_cols, categorical_cols, date_cols)
    
    # Case 2: Distribution of single numeric column (histogram)
    if len(numeric_cols) == 1 and not categorical_cols and len(df) > 5:
        return _create_histogram(df, numeric_cols)
    
    # Case 3: Pie chart for aggregated data (1 categorical + 1 numeric, few rows)
    if len(categorical_cols) == 1 and len(numeric_cols) == 1 and len(df) <= 10:
        return _create_pie_chart(df, numeric_cols, categorical_cols)
    
    # Case 4: Bar chart (categorical + numeric) - Most common
    if categorical_cols and numeric_cols:
        return _create_bar_chart(df, numeric_cols, categorical_cols)
    
    # Case 5: Scatter plot (2+ numeric columns)
    if len(numeric_cols) >= 2:
        return _create_scatter_chart(df, numeric_cols, categorical_cols)
    
    return None

def _create_bar_chart(df, numeric_cols, categorical_cols):
    """Create a bar chart."""
    if not categorical_cols or not numeric_cols:
        return None
    
    x_col = categorical_cols[0]
    y_col = numeric_cols[0]
    
    # Sort by y value for better visualization
    df_sorted = df.sort_values(by=y_col, ascending=False)
    
    fig = px.bar(
        df_sorted,
        x=x_col,
        y=y_col,
        title=f"{y_col.replace('_', ' ').title()} by {x_col.replace('_', ' ').title()}",
        template="plotly_white",
        text=y_col,
        color=y_col,
        color_continuous_scale="Blues"
    )
    
    fig.update_traces(texttemplate='%{text:.2s}', textposition='outside')
    fig.update_layout(
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        showlegend=False,
        height=500
    )
    
    return fig

def _create_line_chart(df, numeric_cols, categorical_cols, date_cols):
    """Create a line chart (good for time series)."""
    
    x_col = date_cols[0] if date_cols else (categorical_cols[0] if categorical_cols else None)
    y_col = numeric_cols[0] if numeric_cols else None
    
    if not x_col or not y_col:
        return None
    
    # Sort by x for proper line
    df_sorted = df.sort_values(by=x_col)
    
    fig = px.line(
        df_sorted,
        x=x_col,
        y=y_col,
        title=f"{y_col.replace('_', ' ').title()} Over Time",
        template="plotly_white",
        markers=True
    )
    
    fig.update_traces(line=dict(color='#1f77b4', width=3))
    fig.update_layout(
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        height=500
    )
    
    return fig

def _create_pie_chart(df, numeric_cols, categorical_cols):
    """Create a pie chart (good for showing proportions)."""
    if not categorical_cols or not numeric_cols:
        return None
    
    label_col = categorical_cols[0]
    value_col = numeric_cols[0]
    
    fig = px.pie(
        df,
        names=label_col,
        values=value_col,
        title=f"{value_col.replace('_', ' ').title()} Distribution by {label_col.replace('_', ' ').title()}",
        template="plotly_white",
        hole=0.3  # Donut chart style
    )
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=500)
    
    return fig

def _create_scatter_chart(df, numeric_cols, categorical_cols):
    """Create a scatter plot (good for correlations)."""
    if len(numeric_cols) < 2:
        return None
    
    x_col = numeric_cols[0]
    y_col = numeric_cols[1]
    color_col = categorical_cols[0] if categorical_cols else None
    
    fig = px.scatter(
        df,
        x=x_col,
        y=y_col,
        color=color_col,
        title=f"{y_col.replace('_', ' ').title()} vs {x_col.replace('_', ' ').title()}",
        template="plotly_white",
        size=y_col if len(numeric_cols) == 2 else numeric_cols[2],
        hover_data=df.columns
    )
    
    fig.update_layout(
        xaxis_title=x_col.replace('_', ' ').title(),
        yaxis_title=y_col.replace('_', ' ').title(),
        height=500
    )
    
    return fig

def _create_histogram(df, numeric_cols):
    """Create a histogram (good for distributions)."""
    if not numeric_cols:
        return None
    
    col = numeric_cols[0]
    
    fig = px.histogram(
        df,
        x=col,
        title=f"Distribution of {col.replace('_', ' ').title()}",
        template="plotly_white",
        nbins=20,
        color_discrete_sequence=['#1f77b4']
    )
    
    fig.update_layout(
        xaxis_title=col.replace('_', ' ').title(),
        yaxis_title="Count",
        height=500,
        showlegend=False
    )
    
    return fig
