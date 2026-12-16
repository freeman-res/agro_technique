import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: page
    property int editingId: 0
    property int filterId: 0
    property int selectedMachineId: 0
    function clearForm() { editingId = 0; day.text = backend.today; description.text = ""; cost.text = "" }
    function edit(r) { editingId = r.id; selectedMachineId = r.equipment_id; day.text = r.date; description.text = r.description; cost.text = String(r.cost) }
    function indexFor(rows, id) {
        for (let i = 0; i < rows.length; i++) if (rows[i].id === id) return i
        return rows.length ? 0 : -1
    }
    function historyOptions(rows) {
        let result = [{id: 0, label: "Вся техника"}]
        for (let i = 0; i < rows.length; i++) result.push(rows[i])
        return result
    }
    function hasMachine(rows, id) {
        for (let i = 0; i < rows.length; i++) if (rows[i].id === id) return true
        return false
    }
    Label { text: "Техническое обслуживание"; font.pixelSize: 25; font.bold: true }
    RowLayout {
        Label { text: "История:" }
        ComboBox {
            id: historyFilter; Layout.fillWidth: true
            model: page.historyOptions(backend.allEquipment)
            textRole: "label"; valueRole: "id"
            currentIndex: page.indexFor(model, page.filterId)
            onActivated: { page.filterId = currentValue; backend.filterMaintenance(currentValue) }
        }
    }
    RowLayout {
        Layout.fillWidth: true; Layout.fillHeight: true; spacing: 12
        Rectangle {
            Layout.fillWidth: true; Layout.fillHeight: true; color: "white"; radius: 6; border.color: "#d9e2dc"
            ListView {
                id: maintenanceList
                anchors.fill: parent; anchors.margins: 6; clip: true
                model: backend.maintenance
                delegate: ItemDelegate {
                    required property var modelData
                    width: ListView.view.width; height: 86; highlighted: page.editingId === modelData.id
                    contentItem: ColumnLayout {
                        Label { text: modelData.inventory_number + " — " + modelData.equipment_name; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
                        Label { text: modelData.description; Layout.fillWidth: true; elide: Text.ElideRight }
                        Label { text: modelData.date + "  |  " + modelData.cost + " руб."; color: "#59665e" }
                    }
                    onClicked: page.edit(modelData)
                }
                ScrollBar.vertical: ScrollBar {}
            }
            Label { anchors.centerIn: parent; visible: maintenanceList.count === 0; text: "Нет записей ТО" }
        }
        Frame {
            Layout.preferredWidth: 300; Layout.fillHeight: true
            ColumnLayout {
                anchors.fill: parent
                Label { text: page.editingId ? "Редактирование ТО" : "Регистрация ТО"; font.bold: true; font.pixelSize: 18 }
                Label { text: "Машина" }
                ComboBox {
                    id: machine; Layout.fillWidth: true; model: backend.allEquipment; textRole: "label"; valueRole: "id"
                    currentIndex: page.indexFor(model, page.selectedMachineId)
                    onActivated: page.selectedMachineId = currentValue
                }
                Label { text: "Дата (ГГГГ-ММ-ДД)" }
                TextField { id: day; text: backend.today; Layout.fillWidth: true }
                Label { text: "Работы" }
                TextArea { id: description; Layout.fillWidth: true; Layout.preferredHeight: 85; wrapMode: TextEdit.Wrap; placeholderText: "Что выполнено" }
                Label { text: "Стоимость, руб." }
                TextField { id: cost; Layout.fillWidth: true; placeholderText: "0" }
                Button {
                    text: "Сохранить"; Layout.fillWidth: true
                    onClicked: { if (backend.saveMaintenance(page.editingId, machine.currentIndex < 0 ? 0 : machine.currentValue, day.text, description.text, cost.text)) page.clearForm() }
                }
                Button { text: "Новая запись"; Layout.fillWidth: true; onClicked: page.clearForm() }
                Button { text: "Удалить ТО"; enabled: page.editingId > 0; Layout.fillWidth: true; onClicked: confirmation.open() }
                Item { Layout.fillHeight: true }
            }
        }
    }
    Connections {
        target: backend
        function onDataChanged() {
            if (page.filterId && !page.hasMachine(backend.allEquipment, page.filterId)) page.filterId = 0
            if (page.selectedMachineId && !page.hasMachine(backend.allEquipment, page.selectedMachineId)) { page.selectedMachineId = 0; page.clearForm() }
        }
    }
    Dialog { id: confirmation; anchors.centerIn: Overlay.overlay; modal: true; title: "Удалить запись ТО?"; standardButtons: Dialog.Yes | Dialog.No; onAccepted: { if (backend.deleteMaintenance(page.editingId)) page.clearForm() } }
}
