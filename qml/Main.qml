import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "pages"
import "components"

ApplicationWindow {
    id: window
    visible: true
    width: 1100; height: 720
    minimumWidth: 850; minimumHeight: 600
    title: "АгроТехника — учёт сельскохозяйственной техники"
    color: "#f4f6f5"
    header: ToolBar {
        implicitHeight: 55
        RowLayout {
            anchors.fill: parent; anchors.margins: 12
            Label { text: "АгроТехника"; font.pixelSize: 22; font.bold: true; Layout.fillWidth: true }
            Label { text: "Учёт и обслуживание" }
        }
    }
    RowLayout {
        anchors.fill: parent; anchors.margins: 16; spacing: 16
        ColumnLayout {
            Layout.preferredWidth: 190; Layout.fillHeight: true
            NavButton { text: "Каталог техники"; selected: pages.currentIndex === 0; onClicked: pages.currentIndex = 0 }
            NavButton { text: "Обслуживание"; selected: pages.currentIndex === 1; onClicked: pages.currentIndex = 1 }
            NavButton { text: "Аналитика"; selected: pages.currentIndex === 2; onClicked: pages.currentIndex = 2 }
            Item { Layout.fillHeight: true }
        }
        StackLayout {
            id: pages; Layout.fillWidth: true; Layout.fillHeight: true
            EquipmentPage {}
            MaintenancePage {}
            AnalyticsPage {}
        }
    }
    footer: ToolBar {
        implicitHeight: 50
        Label {
            anchors.fill: parent; anchors.margins: 10
            text: backend.message || "Готово к работе"
            color: backend.isError ? "#b42318" : "#25613f"
            wrapMode: Text.Wrap
        }
    }
}
