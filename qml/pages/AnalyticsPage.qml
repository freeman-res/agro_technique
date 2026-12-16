import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"
ColumnLayout {
    Label { text: "Аналитика"; font.pixelSize: 25; font.bold: true }
    Label { text: "Показатели рассчитываются по текущим данным базы."; color: "#59665e"; Layout.fillWidth: true; wrapMode: Text.Wrap }
    GridLayout {
        columns: 2; Layout.fillWidth: true; columnSpacing: 12; rowSpacing: 12
        MetricCard { heading: "Всего машин"; value: String(backend.stats.total) }
        MetricCard { heading: "Исправные"; value: String(backend.stats.ready) }
        MetricCard { heading: "В эксплуатации"; value: String(backend.stats.active) }
        MetricCard { heading: "На ремонте"; value: String(backend.stats.repair) }
        MetricCard { heading: "Доля эксплуатируемых"; value: backend.stats.activePercent + "%" }
        MetricCard { heading: "Проведено ТО"; value: String(backend.stats.maintenanceCount) }
        MetricCard { heading: "Расходы на ТО"; value: backend.stats.maintenanceCost + " руб."; Layout.columnSpan: 2 }
    }
    Item { Layout.fillHeight: true }
}
