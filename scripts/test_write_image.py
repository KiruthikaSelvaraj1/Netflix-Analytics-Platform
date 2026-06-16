import plotly.express as px
from pathlib import Path

fig = px.bar(x=['a','b'], y=[1,2])
out = Path('docs/samples/test_write_image.png')
try:
    fig.write_image(str(out), scale=2)
    print('WROTE', out.exists())
except Exception as e:
    print('ERROR', e)
