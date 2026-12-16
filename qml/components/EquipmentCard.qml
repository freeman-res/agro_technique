import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
ItemDelegate {
    id: control
    property var record: ({})
    width: ListView.view ? ListView.view.width : 400
    height: 62
    contentItem: RowLayout {
        ColumnLayout {
            Layout.fillWidth: true
            Label { text: control.record.name || ""; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
            Label { text: control.record.inventory_number || ""; color: "#59665e" }
        }
        StatusBadge { status: control.record.status || "" }
    }
}
