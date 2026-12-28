"""Komponen tabel dengan tampilan bersih tanpa blok warna pada sel."""
import pandas as pd

def style_change_table(frame, columns=()):
    styled = frame.style.set_properties(**{
        'text-align': 'left',
        'vertical-align': 'middle',
        'padding': '9px 12px',
        'color': '#273449',
        'background-color': '#ffffff',
        'font-size': '13px',
        'border-bottom': '1px solid #edf0f3',
    })
    styled = styled.set_table_styles([
        {'selector': 'th', 'props': [('background-color', '#ffffff'), ('color', '#667085'),
         ('font-weight', '700'), ('text-align', 'left'), ('padding', '11px 12px'),
         ('border-bottom', '1px solid #dfe4eb'), ('letter-spacing', '.02em')]},
        {'selector': 'td', 'props': [('height', '40px'), ('border-bottom', '1px solid #edf0f3')]},
        {'selector': 'table', 'props': [('border-collapse', 'collapse'), ('width', '100%')]},
    ])
    formats = {}
    for col in columns:
        if col in frame.columns:
            formats[col] = lambda v: ('▲ +' + f'{v:.1f}%') if pd.notna(v) and v > 0 else (('▼ ' + f'{v:.1f}%') if pd.notna(v) and v < 0 else ('—' if pd.isna(v) else '0.0%'))
            def text_color(value):
                if pd.isna(value): return 'color: #98a2b3; font-weight: 500;'
                if value > 0: return 'color: #277653; font-weight: 600;'
                if value < 0: return 'color: #a83245; font-weight: 600;'
                return 'color: #667085; font-weight: 500;'
            styled = styled.map(text_color, subset=[col])
    if formats:
        styled = styled.format(formats)
    return styled
