from matplotlib.figure import Figure
import pandas as pd

def create_line_chart(dataframe: pd.DataFrame, column_name: str, date_column="tgl_pesan") -> Figure:
    fig = Figure(figsize=(4, 3))
    ax = fig.add_subplot(111)

    if column_name not in dataframe.columns or date_column not in dataframe.columns:
        ax.text(0.5, 0.5, 'Kolom tidak ditemukan', ha='center', va='center')
        return fig

    df = dataframe.copy()
    df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
    df = df.dropna(subset=[date_column])
    df = df.sort_values(date_column)

    grouped = df.groupby(df[date_column].dt.to_period("M"))[column_name].sum()
    grouped.index = grouped.index.to_timestamp()

    grouped.plot(kind='line', marker='o', ax=ax, color='#2c3e50')
    ax.set_title(f'Tren Bulanan: {column_name}')
    ax.set_xlabel('bulan_nota')
    ax.set_ylabel(column_name)
    ax.grid(True)
    fig.tight_layout()

    return fig