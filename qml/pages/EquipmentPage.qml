import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

ColumnLayout {
    id: page
    property int editingId: 0
    property var statuses: ["Исправна", "В эксплуатации", "На ремонте"]
    function clearForm() { editingId = 0; number.text = ""; nameField.text = ""; statusBox.currentIndex = 0 }
    function edit(r) { editingId = r.id; number.text = r.inventory_number; nameField.text = r.name; statusBox.currentIndex = statuses.indexOf(r.status) }
    Label { text: "Каталог техники"; font.pixelSize: 25; font.bold: true }
    RowLayout {
        TextField { id: search; placeholderText: "Поиск по номеру или названию"; Layout.fillWidth: true; onTextEdited: backend.filterEquipment(text, filter.currentText || "Все") }
        ComboBox { id: filter; model: ["Все", "Исправна", "В эксплуатации", "На ремонте"]; onActivated: backend.filterEquipment(search.text, currentText) }
    }
    RowLayout {
        Layout.fillHeight: true; Layout.fillWidth: true; spacing: 12
        Rectangle {
            color: "white"; radius: 6; border.color: "#d9e2dc"; Layout.fillHeight: true; Layout.fillWidth: true
            ListView {
                id: equipmentList
                anchors.fill: parent; anchors.margins: 6; clip: true
                model: backend.equipment
                delegate: EquipmentCard {
                    required property var modelData
                    record: modelData; highlighted: page.editingId === modelData.id
                    onClicked: page.edit(modelData)
                }
                ScrollBar.vertical: ScrollBar {}
            }
            Label { anchors.centerIn: parent; visible: equipmentList.count === 0; text: "Техника не найдена" }
        }
        Frame {
            Layout.preferredWidth: 300; Layout.fillHeight: true
            ColumnLayout {
                anchors.fill: parent
                Label { text: page.editingId ? "Редактирование" : "Новая машина"; font.pixelSize: 18; font.bold: true }
                Label { text: "Инвентарный номер" }
                TextField { id: number; Layout.fillWidth: true; placeholderText: "Т-011" }
                Label { text: "Название" }
                TextField { id: nameField; Layout.fillWidth: true; placeholderText: "Трактор" }
                Label { text: "Состояние" }
                ComboBox { id: statusBox; model: page.statuses; Layout.fillWidth: true }
                Button { text: "Сохранить"; Layout.fillWidth: true; onClicked: { if (backend.saveEquipment(page.editingId, number.text, nameField.text, statusBox.currentText)) page.clearForm() } }
                Button { text: "Новая запись"; Layout.fillWidth: true; onClicked: page.clearForm() }
                Button { text: "Удалить"; enabled: page.editingId > 0; Layout.fillWidth: true; onClicked: confirmation.open() }
                Item { Layout.fillHeight: true }
            }
        }
    }
    Dialog {
        id: confirmation; anchors.centerIn: Overlay.overlay; modal: true; title: "Удаление техники"; standardButtons: Dialog.Yes | Dialog.No
        Label { text: "Удалить машину и всю историю её ТО?" }
        onAccepted: { if (backend.deleteEquipment(page.editingId)) page.clearForm() }
    }
}
