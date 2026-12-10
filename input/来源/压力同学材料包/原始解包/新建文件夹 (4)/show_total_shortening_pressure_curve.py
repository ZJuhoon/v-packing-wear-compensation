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
from System.Windows.Forms.DataVisualization.Charting import (
    Chart, ChartArea, MarkerStyle, Series, SeriesChartType,
)

PACKING_MODE = False
data_path = u'D:/\u5bc6\u5c01\u76f8\u5173/seal_recovery/0.45_zibuxihua/radial_contact_pressure_curve.json'
rows = JavaScriptSerializer().DeserializeObject(File.ReadAllText(data_path))

window = Form()
try:
    window.Text = (u'\u5206\u9053\u586b\u6599\u8f74\u5411\u7f29\u77ed\u91cf\u2014\u87ba\u6746\u5f84\u5411\u63a5\u89e6\u538b\u529b [\u8f93\u5165\u67e5\u8be2]'
                   if PACKING_MODE else
                   u'\u586b\u6599\u603b\u8f74\u5411\u7f29\u77ed\u91cf\u2014\u87ba\u6746\u5f84\u5411\u63a5\u89e6\u538b\u529b [\u8f93\u5165\u67e5\u8be2]')
    window.StartPosition = FormStartPosition.CenterScreen
    window.ClientSize = Size(980, 680)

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
    label.Text = u'\u8f74\u5411\u7f29\u77ed\u91cf (\u03bcm)'
    label.AutoSize = True
    label.Location = Point(12, 11)
    panel.Controls.Add(label)
    lookup_box = TextBox()
    lookup_box.Location = Point(158, 7)
    lookup_box.Width = 130
    lookup_box.Text = '20'
    panel.Controls.Add(lookup_box)
    lookup_button = Button()
    lookup_button.Text = u'\u67e5\u8be2'
    lookup_button.Location = Point(300, 6)
    lookup_button.Size = Size(76, 26)
    panel.Controls.Add(lookup_button)
    readout = Label()
    readout.Text = u'\u8f93\u5165\u8f74\u5411\u7f29\u77ed\u91cf\uff0c\u6309\u56de\u8f66\u6216\u70b9\u67e5\u8be2'
    readout.AutoSize = True
    readout.Location = Point(12, 40)
    panel.Controls.Add(readout)

    chart = Chart()
    chart.Dock = DockStyle.Fill
    layout.Controls.Add(chart, 0, 1)
    area = ChartArea('curve')
    area.AxisX.Title = (u'\u8be5\u9053\u586b\u6599\u5b9e\u9645\u8f74\u5411\u7f29\u77ed\u91cf (\u03bcm)'
                        if PACKING_MODE else
                        u'\u4e09\u9053\u586b\u6599\u5b9e\u9645\u603b\u8f74\u5411\u7f29\u77ed\u91cf (\u03bcm)')
    area.AxisY.Title = u'\u5bf9\u87ba\u6746\u754c\u9762\u9762\u79ef\u52a0\u6743\u5e73\u5747\u5f84\u5411\u63a5\u89e6\u538b\u529b (MPa)'
    area.AxisX.MajorGrid.LineColor = Color.Gainsboro
    area.AxisY.MajorGrid.LineColor = Color.Gainsboro
    chart.ChartAreas.Add(area)

    colors = (Color.SteelBlue, Color.DarkOrange, Color.SeaGreen)
    coordinates = []
    if PACKING_MODE:
        for ring in range(3):
            coordinates.append([(float(row['rings'][ring]['axial_shortening_um']),
                                 float(row['rings'][ring]['interface_area_weighted_mean_pressure_MPa']))
                                for row in rows])
    else:
        coordinates.append([(float(row['overall']['total_axial_shortening_um']),
                             float(row['overall']['interface_area_weighted_mean_pressure_MPa']))
                            for row in rows])

    for index, coords in enumerate(coordinates):
        series = Series(u'\u5bc6\u5c01\u5708%d' % (index + 1) if PACKING_MODE else 'Overall')
        series.ChartArea = area.Name
        series.ChartType = SeriesChartType.Line
        series.BorderWidth = 2
        series.MarkerStyle = getattr(MarkerStyle, 'None')
        series.Color = colors[index]
        for x, y in coords:
            series.Points.AddXY(x, y)
        chart.Series.Add(series)
    chart.Legends.Add('legend')
    for series in chart.Series:
        series.Legend = 'legend'

    def values_at(coords, x):
        values = []
        for start, end in zip(coords, coords[1:]):
            x1, y1 = start
            x2, y2 = end
            if min(x1, x2) <= x <= max(x1, x2):
                if x1 == x2:
                    values.extend([y1, y2])
                else:
                    values.append(y1 + (x - x1) * (y2 - y1) / (x2 - x1))
        return values

    min_x = min(point[0] for coords in coordinates for point in coords)
    max_x = max(point[0] for coords in coordinates for point in coords)

    def query(sender, event):
        try:
            x = float(lookup_box.Text.strip().replace(',', '.'))
        except (ValueError, OverflowError):
            x = Double.NaN
        if Double.IsNaN(x) or Double.IsInfinity(x):
            readout.Text = u'\u8bf7\u8f93\u5165\u6570\u5b57 (\u03bcm)'
            return
        if x < min_x or x > max_x:
            readout.Text = u'\u67e5\u8be2\u8303\u56f4 %.6f\u2013%.6f \u03bcm' % (min_x, max_x)
            return
        values = []
        for index, coords in enumerate(coordinates):
            found = values_at(coords, x)
            name = u'\u5bc6\u5c01\u5708%d' % (index + 1) if PACKING_MODE else u'\u603b\u4f53'
            values.append('%s: %s MPa' % (name, '%.4f' % found[0] if found else u'\u65e0\u4ea4\u70b9'))
        readout.Text = u'x = %.5f \u03bcm    %s' % (x, '    '.join(values))

    def query_on_enter(sender, event):
        if event.KeyCode == Keys.Enter:
            event.SuppressKeyPress = True
            query(sender, event)

    lookup_button.Click += query
    lookup_box.KeyDown += query_on_enter

    if '--check' in getattr(sys, 'argv', []):
        for series in chart.Series:
            last = series.Points[series.Points.Count - 1]
            print('%s: %d points | Last %.8f, %.8f' % (series.Name, series.Points.Count, last.XValue, last.YValues[0]))
    else:
        window.ShowDialog()
finally:
    window.Dispose()
