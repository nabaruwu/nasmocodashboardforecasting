"""Elemen UI kecil yang dipakai lintas halaman."""
import pandas as pd

def change_badge(value):
    if pd.isna(value):
        return '<span class="change-pill change-flat">— Belum ada pembanding</span>'
    if value > 0:
        return f'<span class="change-pill change-up">▲ Naik {value:+.1f}%</span>'
    if value < 0:
        return f'<span class="change-pill change-down">▼ Turun {value:.1f}%</span>'
    return '<span class="change-pill change-flat">● Tetap 0.0%</span>'

def style_chart(fig):
    fig.update_layout(
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff',
        font=dict(family='DM Sans, Arial, sans-serif', size=15, color='#111827'),
        title_font=dict(size=19, color='#111827'),
        legend=dict(font=dict(size=14, color='#111827')),
        margin=dict(l=35, r=35, t=65, b=45)
    )
    fig.update_xaxes(title_font=dict(size=15, color='#111827'), tickfont=dict(size=13, color='#111827'),
                     gridcolor='#e5e7eb', zerolinecolor='#94a3b8', linecolor='#64748b')
    fig.update_yaxes(title_font=dict(size=15, color='#111827'), tickfont=dict(size=13, color='#111827'),
                     gridcolor='#e5e7eb', zerolinecolor='#94a3b8', linecolor='#64748b')
    return fig

