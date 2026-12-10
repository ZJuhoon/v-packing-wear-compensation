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
from System.Windows.Forms import (
    BorderStyle, Button, DockStyle, Form, FormStartPosition, Keys, Label,
    MouseButtons, Panel, RowStyle, SizeType, TableLayoutPanel, TextBox,
)
from System.Windows.Forms.DataVisualization.Charting import (
    Chart, ChartArea, MarkerStyle, Series, SeriesChartType,
)

data_path = u'D:/\u5bc6\u5c01\u76f8\u5173/seal_recovery/0.45_zibuxihua/gland_curve_0p45mm.json'
rows = JavaScriptSerializer().DeserializeObject(File.ReadAllText(data_path))

window = Form()
try:
    window.Text = u'\u538b\u76d6\u529b\u2014\u586b\u6599\u5b9e\u9645\u603b\u7f29\u77ed\u91cf' + u' [\u8f93\u5165\u67e5\u8be2 V2]'
    window.StartPosition = FormStartPosition.CenterScreen
    window.ClientSize = Size(900, 560)

    layout = TableLayoutPanel()
    layout.Dock = DockStyle.Fill
    layout.ColumnCount = 1
    layout.RowCount = 2
    layout.RowStyles.Add(RowStyle(SizeType.Absolute, 72))
    layout.RowStyles.Add(RowStyle(SizeType.Percent, 100))
    window.Controls.Add(layout)

    query_panel = Panel()
    query_panel.Dock = DockStyle.Fill
    query_panel.BorderStyle = BorderStyle.FixedSingle
    layout.Controls.Add(query_panel, 0, 0)

    query_label = Label()
    query_label.Text = u'\u603b\u7f29\u77ed\u91cf (\u03bcm)'
    query_label.AutoSize = True
    query_label.Location = Point(12, 11)
    query_panel.Controls.Add(query_label)

    lookup_box = TextBox()
    lookup_box.Location = Point(158, 7)
    lookup_box.Width = 130
    lookup_box.Text = '20'
    query_panel.Controls.Add(lookup_box)

    lookup_button = Button()
    lookup_button.Text = u'\u67e5\u8be2'
    lookup_button.Location = Point(300, 6)
    lookup_button.Size = Size(76, 26)
    query_panel.Controls.Add(lookup_button)

    readout = Label()
    readout.Text = u'\u8f93\u5165\u603b\u7f29\u77ed\u91cf\uff0c\u6309\u56de\u8f66\u6216\u70b9\u67e5\u8be2'
    readout.AutoSize = True
    readout.Location = Point(12, 40)
    query_panel.Controls.Add(readout)

    chart = Chart()
    chart.Dock = DockStyle.Fill
    layout.Controls.Add(chart, 0, 1)
    area = ChartArea('curve')
    area.AxisX.Title = u'\u4e09\u9053\u586b\u6599\u5b9e\u9645\u603b\u7f29\u77ed\u91cf (\u03bcm)'
    area.AxisY.Title = u'\u538b\u76d6\u8f74\u5411\u538b\u7d27\u529b (N)'
    area.AxisX.MajorGrid.LineColor = Color.Gainsboro
    area.AxisY.MajorGrid.LineColor = Color.Gainsboro
    chart.ChartAreas.Add(area)

    series = Series('Results')
    series.ChartArea = area.Name
    series.ChartType = SeriesChartType.Line
    series.BorderWidth = 2
    series.MarkerStyle = getattr(MarkerStyle, 'None')
    series.Color = Color.SteelBlue
    for row in rows:
        shortening = float(row['total_shortening_um'])
        force = float(row['applied_force_minus_z_N'])
        index = series.Points.AddXY(shortening, force)
        series.Points[index].ToolTip = 't = %.3f s | %.4f um | %.2f N' % (
            row['time_s'], shortening, force,
        )
    chart.Series.Add(series)
    coordinates = [(float(row['total_shortening_um']), float(row['applied_force_minus_z_N'])) for row in rows]
    projection = {}

    def remember_plot(sender, event):
        if event.ChartElement == area:
            for name, axis in [('shortening', area.AxisX), ('force', area.AxisY)]:
                low = axis.ScaleView.ViewMinimum
                high = axis.ScaleView.ViewMaximum
                projection[name] = (low, high, axis.ValueToPixelPosition(low), axis.ValueToPixelPosition(high))

    def pixel_value(name, pixel):
        low, high, first, last = projection[name]
        if first != last and min(first, last) <= pixel <= max(first, last):
            return low + (high - low) * (pixel - first) / (last - first)

    def forces_at(shortening, mouse_force=None):
        candidates = []
        for start, end in zip(coordinates, coordinates[1:]):
            start_x, start_force = start
            end_x, end_force = end
            if min(start_x, end_x) <= shortening <= max(start_x, end_x):
                if start_x == end_x:
                    if mouse_force is None:
                        candidates.extend([start_force, end_force])
                    else:
                        candidates.append(min(max(mouse_force, min(start_force, end_force)), max(start_force, end_force)))
                else:
                    fraction = (shortening - start_x) / (end_x - start_x)
                    candidates.append(start_force + fraction * (end_force - start_force))
        return candidates

    def show_coordinates(sender, event):
        if event.Button != MouseButtons.Left or len(projection) != 2:
            return
        shortening = pixel_value('shortening', event.X)
        mouse_force = pixel_value('force', event.Y)
        if shortening is None or mouse_force is None:
            return
        candidates = forces_at(shortening, mouse_force)
        if candidates:
            force = min(candidates, key=lambda value: abs(value - mouse_force))
            readout.Text = u'\u603b\u7f29\u77ed\u91cf %.3f \u03bcm    \u8f74\u5411\u538b\u7d27\u529b %.2f N    (\u6309\u66f2\u7ebf\u7ebf\u6027\u63d2\u503c)' % (shortening, force)

    max_shortening = max(shortening for shortening, force in coordinates)

    def query_force(sender, event):
        try:
            shortening = float(lookup_box.Text.strip().replace(',', '.'))
        except (ValueError, OverflowError):
            shortening = Double.NaN
        if Double.IsNaN(shortening) or Double.IsInfinity(shortening):
            readout.Text = u'\u8bf7\u8f93\u5165\u6570\u5b57 (\u03bcm)'
            return
        if not 0.0 <= shortening <= max_shortening:
            readout.Text = u'\u67e5\u8be2\u8303\u56f4 0\u2013%.8f \u03bcm' % max_shortening
            return
        candidates = forces_at(shortening)
        if candidates:
            minimum = min(candidates)
            maximum = max(candidates)
            if round(minimum, 2) == round(maximum, 2):
                readout.Text = u'\u538b\u7d27\u529b %.2f N' % (0.0 if abs(minimum) < 0.005 else minimum)
            else:
                readout.Text = u'\u591a\u4e2a\u4ea4\u70b9\uff0c\u538b\u7d27\u529b %.2f\u2013%.2f N' % (minimum, maximum)

    def query_on_enter(sender, event):
        if event.KeyCode == Keys.Enter:
            event.SuppressKeyPress = True
            query_force(sender, event)

    lookup_button.Click += query_force
    lookup_box.KeyDown += query_on_enter
    chart.PostPaint += remember_plot
    chart.MouseClick += show_coordinates

    if '--check' in getattr(sys, 'argv', []):
        last = series.Points[series.Points.Count - 1]
        print('Points: %d | Last: %.8f um, %.8f N' % (
            series.Points.Count, last.XValue, last.YValues[0],
        ))
    else:
        window.ShowDialog()
finally:
    window.Dispose()
