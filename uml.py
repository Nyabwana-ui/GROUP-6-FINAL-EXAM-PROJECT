"""Generate the editable diagrams.net UML class diagram."""

from pathlib import Path
from xml.etree import ElementTree as ET
from xml.dom import minidom


ROOT = Path(__file__).resolve().parent
OUTPUT_PATH = ROOT / "project_uml.xml"

CLASS_STYLE = (
    "html=1;whiteSpace=wrap;rounded=0;align=left;verticalAlign=top;"
    "spacingLeft=8;spacingRight=8;spacingTop=6;fillColor={fill};"
    "strokeColor=#333333;fontSize=12;"
)
EDGE_STYLE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;"
    "strokeColor=#333333;fontSize=11;labelBackgroundColor=#ffffff;"
)


def _class_value(name, attributes=(), methods=(), abstract=False, stereotype=None):
    heading = f"<div style=\"text-align:center;font-weight:bold\">"
    if stereotype:
        heading += f"&lt;&lt;{stereotype}&gt;&gt;<br>"
    if abstract:
        heading += "&lt;&lt;abstract&gt;&gt;<br>"
    heading += f"{name}</div>"
    sections = [heading]
    if attributes:
        sections.append("<hr><div>" + "<br>".join(attributes) + "</div>")
    if methods:
        sections.append("<hr><div>" + "<br>".join(methods) + "</div>")
    return "".join(sections)


def _add_vertex(root, cell_id, value, x, y, width, height, fill="#ffffff", style=None):
    attributes = {
        "id": cell_id,
        "value": value,
        "style": style or CLASS_STYLE.format(fill=fill),
        "vertex": "1",
        "parent": "1",
    }
    cell = ET.SubElement(root, "mxCell", attributes)
    ET.SubElement(
        cell,
        "mxGeometry",
        {
            "x": str(x),
            "y": str(y),
            "width": str(width),
            "height": str(height),
            "as": "geometry",
        },
    )


def _add_edge(root, cell_id, source, target, label="", style=""):
    cell = ET.SubElement(
        root,
        "mxCell",
        {
            "id": cell_id,
            "value": label,
            "style": EDGE_STYLE + style,
            "edge": "1",
            "parent": "1",
            "source": source,
            "target": target,
        },
    )
    ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})


def build_diagram():
    mxfile = ET.Element(
        "mxfile",
        {
            "host": "app.diagrams.net",
            "agent": "uml.py",
            "version": "24.7.17",
            "type": "device",
        },
    )
    diagram = ET.SubElement(
        mxfile,
        "diagram",
        {"id": "student-savings-uml", "name": "UML Class Diagram"},
    )
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        {
            "dx": "1800",
            "dy": "1300",
            "grid": "1",
            "gridSize": "10",
            "guides": "1",
            "tooltips": "1",
            "connect": "1",
            "arrows": "1",
            "fold": "1",
            "page": "1",
            "pageScale": "1",
            "pageWidth": "1800",
            "pageHeight": "1300",
            "math": "0",
            "shadow": "0",
        },
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", {"id": "0"})
    ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})

    text_style = (
        "text;html=1;align=left;verticalAlign=middle;whiteSpace=wrap;"
        "rounded=0;fontStyle=1;fontSize=18;fontColor=#1a1a1a;"
    )
    _add_vertex(root, "section_domain", "DOMAIN MODEL", 30, 10, 300, 30, style=text_style)
    _add_vertex(
        root,
        "section_services",
        "APPLICATION SERVICES AND TERMINAL",
        30,
        720,
        520,
        30,
        style=text_style,
    )

    classes = (
        ("Person", "Person", ("# _full_name: str", "# _person_id"),
         ("+ full_name: str {read-only}", "+ person_id {read-only}",
          "+ describe_role(): str {abstract}"), 40, 60, 260, 155, True, None, "#f5f5f5"),
        ("Student", "Student", ("# _student_number: str",),
         ("+ student_number: str {read-only}", "+ describe_role(): str"),
         40, 300, 260, 125, False, None, "#ffffff"),
        ("Staff", "Staff", ("# _username: str",),
         ("+ username: str {read-only}",), 360, 300, 250, 105, False, None, "#ffffff"),
        ("Administrator", "Administrator", (),
         ("+ describe_role(): str",), 320, 500, 250, 90, False, None, "#ffffff"),
        ("Treasurer", "Treasurer", (),
         ("+ describe_role(): str",), 610, 500, 240, 90, False, None, "#ffffff"),
        ("Account", "Account", ("# _account_number: str", "# _balance: float"),
         ("+ account_number: str {read-only}", "+ balance: float {read-only}",
          "+ deposit(amount): float", "+ withdraw(amount): float",
          "+ can_withdraw(): bool {abstract}"), 700, 60, 290, 190, True, None, "#f5f5f5"),
        ("RegularSavingsAccount", "RegularSavingsAccount", (),
         ("+ can_withdraw(): bool = True",), 650, 370, 280, 95, False, None, "#ffffff"),
        ("FixedSavingsAccount", "FixedSavingsAccount", (),
         ("+ can_withdraw(): bool = False",), 970, 370, 280, 95, False, None, "#ffffff"),
        ("TransactionRequest", "TransactionRequest", ("# _amount: float",),
         ("+ amount: float {read-only}", "+ apply(account): float {abstract}"),
         1320, 60, 290, 145, True, None, "#f5f5f5"),
        ("DepositRequest", "DepositRequest", (),
         ("+ apply(account): float",), 1240, 300, 260, 90, False, None, "#ffffff"),
        ("WithdrawalRequest", "WithdrawalRequest", (),
         ("+ apply(account): float",), 1530, 300, 260, 90, False, None, "#ffffff"),
        ("ManagementService", "ManagementService {static methods}", (),
         ("+ register_student(...): int", "+ review_student(id, decision, actor)",
          "+ open_account(student_id, type, actor): str", "+ create_treasurer(..., actor)",
          "+ reset_student_password(username, password, actor)",
          "+ pending_students()", "+ students()", "+ summary(): dict"),
         40, 780, 380, 200, False, None, "#eaf2f8"),
        ("TransactionService", "TransactionService {static methods}", (),
         ("+ student_accounts(user_id)", "+ submit_request(user_id, account_id, kind, amount)",
          "+ requests()", "+ review_request(request_id, decision, actor)",
          "+ my_requests(user_id)", "+ my_transactions(user_id)", "+ all_transactions()"),
         470, 780, 390, 210, False, None, "#eaf2f8"),
        ("AuthService", "AuthService {static methods}", (),
         ("+ ensure_default_admin()", "+ login(username, password)",
          "+ register_student(...)"), 900, 780, 300, 135, False, None, "#eaf2f8"),
        ("TerminalApp", "TerminalApp", ("- _input, _password, _output",),
         ("+ run()", "- _login(required_role)", "- _student_menu(user)",
          "- _register_student(actor)", "- _administrator_menu(user)",
          "- _reset_student_password(actor)", "- _treasurer_menu(user)"),
         1250, 780, 320, 165, False, None, "#eaf2f8"),
        ("Database", "database module", (),
         ("+ connect()", "+ initialize_database()"),
         500, 1070, 250, 100, False, None, "#fff2cc"),
        ("Validation", "validation module", (),
         ("+ hash_password(password)", "+ verify_password(password, stored)"),
         820, 1070, 300, 100, False, None, "#fff2cc"),
    )
    for (cell_id, name, attributes, methods, x, y, width, height,
         abstract, stereotype, fill) in classes:
        _add_vertex(
            root,
            cell_id,
            _class_value(name, attributes, methods, abstract, stereotype),
            x,
            y,
            width,
            height,
            fill,
        )

    key_text = (
        "<div style=\"font-weight:bold\">UML RELATIONSHIP KEY</div><br>"
        "<b>Hollow triangle - inheritance / generalization:</b> specialized class is-a base class.<br>"
        "<b>Hollow diamond - aggregation:</b> whole-part relationship; parts can be managed independently.<br>"
        "<b>Filled diamond - composition:</b> strong ownership; the whole controls the part's lifecycle. "
        "No composition is modeled in this application.<br>"
        "<b>Plain line - association:</b> objects are related or collaborate.<br>"
        "<b>Dashed arrow - dependency:</b> a class temporarily uses another.<br>"
        "<b>Multiplicity:</b> 1 = exactly one; 0..* = zero or many.<br><br>"
        "Protected-by-convention fields use #; private fields use -. "
        "Properties have no setter. Abstract classes are marked &lt;&lt;abstract&gt;&gt;."
        "<br><br>Aggregation shown for Student-Account is represented in storage by "
        "accounts.student_id; the service layer loads accounts rather than storing an account list on Student."
    )
    _add_vertex(
        root,
        "RelationshipKey",
        key_text,
        1210,
        950,
        570,
        280,
        style=(
            "html=1;whiteSpace=wrap;rounded=1;align=left;verticalAlign=top;"
            "spacing=8;fillColor=#f5f5f5;strokeColor=#666666;fontSize=12;"
        ),
    )

    inheritance = "endArrow=block;endFill=0;endSize=14;"
    for cell_id, source, target in (
        ("inherits_student_person", "Student", "Person"),
        ("inherits_staff_person", "Staff", "Person"),
        ("inherits_admin_staff", "Administrator", "Staff"),
        ("inherits_treasurer_staff", "Treasurer", "Staff"),
        ("inherits_regular_account", "RegularSavingsAccount", "Account"),
        ("inherits_fixed_account", "FixedSavingsAccount", "Account"),
        ("inherits_deposit_request", "DepositRequest", "TransactionRequest"),
        ("inherits_withdrawal_request", "WithdrawalRequest", "TransactionRequest"),
    ):
        _add_edge(root, cell_id, source, target, "is-a", inheritance)

    _add_edge(
        root,
        "student_accounts",
        "Student",
        "Account",
        "owns - Student 1 : Account 0..*",
        "startArrow=diamond;startFill=0;startSize=14;endArrow=none;",
    )
    _add_edge(
        root,
        "request_account_association",
        "TransactionRequest",
        "Account",
        "targets - Request 0..* : Account 1",
        "endArrow=none;startArrow=none;",
    )
    dependency = "dashed=1;endArrow=open;strokeColor=#666666;"
    for cell_id, source, target, label in (
        ("transactionservice_account", "TransactionService", "Account", "builds account objects"),
        ("transactionservice_request", "TransactionService", "TransactionRequest", "creates / applies"),
        ("terminal_auth", "TerminalApp", "AuthService", ""),
        ("terminal_management", "TerminalApp", "ManagementService", ""),
        ("terminal_transactions", "TerminalApp", "TransactionService", ""),
        ("services_database", "ManagementService", "Database", "uses"),
        ("transactions_database", "TransactionService", "Database", "uses"),
        ("auth_database", "AuthService", "Database", "uses"),
        ("auth_validation", "AuthService", "Validation", "password hashing"),
        ("management_validation", "ManagementService", "Validation", "password hashing"),
    ):
        _add_edge(root, cell_id, source, target, label, dependency)

    return mxfile


def main():
    xml_bytes = ET.tostring(build_diagram(), encoding="utf-8")
    formatted = minidom.parseString(xml_bytes).toprettyxml(
        indent="  ", encoding="utf-8"
    )
    OUTPUT_PATH.write_bytes(formatted)
    print(f"UML diagram written to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
   
