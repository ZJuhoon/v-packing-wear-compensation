import sys
import clr

clr.AddReference('System.Windows.Forms')
clr.AddReference('System.Windows.Forms.DataVisualization')
clr.AddReference('System.Drawing')
clr.AddReference('System.Web.Extensions')

from System import Double
from System.Drawing import Color, Point, Size
from System.IO import File
from System.Web.Script.Serialization import JavaScriptSerializer
from System.Windows.Forms import (Button, DockStyle, Form, FormStartPosition,
    Keys, Label, Panel, RowStyle, SizeType, TableLayoutPanel, TextBox)
from System.Windows.Forms.DataVisualization.Charting import (Chart, ChartArea,
    MarkerStyle, Series, SeriesChartType)

data_path = u'D:/\u5bc6\u5c01\u76f8\u5173/seal_recovery/0.45_zibuxihua/radial_contact_pressure_curve.json'
rows = JavaScriptSerializer().DeserializeObject(File.ReadAllText(data_path))
colors = [Color.SteelBlue, Color.DarkOrange, Color.SeaGreen]
coordinates = []
window = Form()
try:
    window.Text = u'\u586b\u6599\u5bc6\u5c01\u5708\u5f84\u5411\u53d8\u5f62\u2014\u87ba\u6746\u63a5\u89e6\u538b\u529b [\u67e5\u8be2]'
    window.StartPosition = FormStartPosition.CenterScreen
    window.ClientSize = Size(980, 620)
    layout = TableLayoutPanel()
    layout.Dock = DockStyle.Fill
    layout.ColumnCount = 1
    layout.RowCount = 2
    layout.RowStyles.Add(RowStyle(SizeType.Absolute, 72))
    layout.RowStyles.Add(RowStyle(SizeType.Percent, 100))
    window.Controls.Add(layout)
    panel = Panel()
    panel.Dock = DockStyle.Fill
    layout.Controls.Add(panel, 0, 0)
    label = Label()
    label.Text = u'\u5f84\u5411\u5185\u79fb\u53d8\u5316 (\u03bcm)'
    label.AutoSize = True
    label.Location = Point(12, 11)
    panel.Controls.Add(label)
    box = TextBox()
    box.Location = Point(180, 7)
    box.Width = 130
    box.Text = '0'
    panel.Controls.Add(box)
    button = Button()
    button.Text = u'\u67e5\u8be2'
    button.Location = Point(320, 6)
    button.Size = Size(76, 26)
    panel.Controls.Add(button)
    readout = Label()
    readout.Text = u'\u8f93\u5165\u5f84\u5411\u53d8\u5f62\u53d8\u5316\uff0c\u6309\u56de\u8f66\u6216\u70b9\u67e5\u8be2'
    readout.AutoSize = True
    readout.Location = Point(12, 40)
    panel.Controls.Add(readout)
    chart = Chart()
    chart.Dock = DockStyle.Fill
    layout.Controls.Add(chart, 0, 1)
    area = ChartArea('curve')
    area.AxisX.Title = u'\u5bc6\u5c01\u5708\u5185\u4fa7\u754c\u9762\u5e73\u5747\u5f84\u5411\u5185\u79fb\u53d8\u5316 (\u03bcm, \u76f8\u5bf9\u7b2c\u4e00\u4e2a\u7ed3\u679c\u96c6)'
    area.AxisY.Title = u'\u87ba\u6746\u754c\u9762\u9762\u79ef\u52a0\u6743\u5e73\u5747\u5f84\u5411\u63a5\u89e6\u538b\u529b (MPa)'
    area.AxisX.MajorGrid.LineColor = Color.Gainsboro
    area.AxisY.MajorGrid.LineColor = Color.Gainsboro
    area.CursorX.IsUserEnabled = True
    area.CursorX.IsUserSelectionEnabled = True
    area.AxisX.ScaleView.Zoomable = True
    chart.ChartAreas.Add(area)
    series_list = []
    for ring in range(3):
        series = Series('Packing %d' % (ring + 1))
        series.ChartArea = area.Name
        series.ChartType = SeriesChartType.Line
        series.BorderWidth = 2
        series.MarkerStyle = getattr(MarkerStyle, 'None')
        series.Color = colors[ring]
        coords = []
        for row in rows:
            metric = row['rings'][ring]
            x = float(metric['radial_inward_change_um'])
            y = float(metric['interface_area_weighted_mean_pressure_MPa'])
            i = series.Points.AddXY(x, y)
            series.Points[i].ToolTip = 'Ring %d | t=%.3f s | %.5f um | %.5f MPa' % (ring + 1, row['time_s'], x, y)
            coords.append((x, y))
        chart.Series.Add(series)
        series_list.append(series)
        coordinates.append(coords)
    chart.Legends.Add('legend')
    for series in series_list:
        series.Legend = 'legend'

    def at_x(coords, x):
        found = []
        for (x1, y1), (x2, y2) in zip(coords, coords[1:]):
            if min(x1, x2) <= x <= max(x1, x2):
                found.append(y1 if x1 == x2 else y1 + (x-x1)*(y2-y1)/(x2-x1))
        return found

    min_x = min(p[0] for c in coordinates for p in c)
    max_x = max(p[0] for c in coordinates for p in c)
    def query(sender, event):
        try:
            x = float(box.Text.strip().replace(',', '.'))
        except (ValueError, OverflowError):
            x = Double.NaN
        if Double.IsNaN(x) or Double.IsInfinity(x):
            readout.Text = u'\u8bf7\u8f93\u5165\u6709\u6548\u6570\u5b57 (\u03bcm)'
        elif not min_x <= x <= max_x:
            readout.Text = u'\u67e5\u8be2\u8303\u56f4 %.6f \u81f3 %.6f \u03bcm' % (min_x, max_x)
        else:
            parts = []
            for ring, coords in enumerate(coordinates, 1):
                vals = at_x(coords, x)
                parts.append('R%d: %s MPa' % (ring, '%.4f' % vals[0] if vals else u'\u65e0\u4ea4\u70b9'))
            readout.Text = 'x = %.5f um    %s' % (x, '    '.join(parts))
    def enter(sender, event):
        if event.KeyCode == Keys.Enter:
            event.SuppressKeyPress = True
            query(sender, event)
    button.Click += query
    box.KeyDown += enter
    if '--check' in getattr(sys, 'argv', []):
        for ring, series in enumerate(series_list, 1):
            last = series.Points[series.Points.Count - 1]
            print('Packing %d: %d points | Last: %.8f um, %.8f MPa' % (ring, series.Points.Count, last.XValue, last.YValues[0]))
    else:
        window.ShowDialog()
finally:
    window.Dispose()
