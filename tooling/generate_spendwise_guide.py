from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path('/Users/tehreemfatima/StudioProjects/spend_wise')
OUTPUT = ROOT / 'docs' / 'SpendWise_Project_and_Technical_Guide.docx'

NAVY = '244B78'
BLUE = '376E9E'
PALE_BLUE = 'EAF2F8'
PALE_GRAY = 'F4F6F7'
LIGHT_BORDER = 'D9D9D9'
WHITE = 'FFFFFF'
BLACK = '000000'
GREEN = '2E7D63'
AMBER = 'A76600'
RED = 'A33A3A'


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd')
        tc_pr.append(shd)
    shd.set(qn('w:fill'), fill)


def set_cell_margins(cell, top=90, start=110, bottom=90, end=110):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in('w:tcMar')
    if tc_mar is None:
        tc_mar = OxmlElement('w:tcMar')
        tc_pr.append(tc_mar)
    for margin, value in (
        ('top', top),
        ('start', start),
        ('bottom', bottom),
        ('end', end),
    ):
        node = tc_mar.find(qn(f'w:{margin}'))
        if node is None:
            node = OxmlElement(f'w:{margin}')
            tc_mar.append(node)
        node.set(qn('w:w'), str(value))
        node.set(qn('w:type'), 'dxa')


def set_cell_border(cell, color=LIGHT_BORDER, size='6'):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in('w:tcBorders')
    if borders is None:
        borders = OxmlElement('w:tcBorders')
        tc_pr.append(borders)
    for edge in ('top', 'start', 'bottom', 'end', 'insideH', 'insideV'):
        tag = f'w:{edge}'
        border = borders.find(qn(tag))
        if border is None:
            border = OxmlElement(tag)
            borders.append(border)
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), size)
        border.set(qn('w:color'), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement('w:tblHeader')
    tbl_header.set(qn('w:val'), 'true')
    tr_pr.append(tbl_header)


def keep_row_together(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement('w:cantSplit')
    tr_pr.append(cant_split)


def set_cell_text(cell, text, *, bold=False, color=BLACK, size=10.5):
    cell.text = ''
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = 1.05
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP


def add_table(document, headers, rows, widths=None):
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    keep_row_together(header_row)
    for index, header in enumerate(headers):
        cell = header_row.cells[index]
        set_cell_shading(cell, NAVY)
        set_cell_border(cell)
        set_cell_margins(cell)
        set_cell_text(cell, header, bold=True, color=WHITE, size=10.5)
        if widths:
            cell.width = Inches(widths[index])
    for row_index, row_values in enumerate(rows):
        row = table.add_row()
        keep_row_together(row)
        fill = WHITE if row_index % 2 == 0 else PALE_GRAY
        for column_index, value in enumerate(row_values):
            cell = row.cells[column_index]
            set_cell_shading(cell, fill)
            set_cell_border(cell)
            set_cell_margins(cell)
            set_cell_text(cell, str(value), size=10.25)
            if widths:
                cell.width = Inches(widths[column_index])
    document.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_status_table(document, rows):
    table = add_table(
        document,
        ['Area', 'Status', 'What this means today'],
        rows,
        widths=[1.65, 1.15, 4.2],
    )
    for row in table.rows[1:]:
        status = row.cells[1].text
        color = GREEN if status == 'Working' else AMBER if status == 'Prepared' else RED
        for run in row.cells[1].paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor.from_string(color)
    return table


def add_heading(document, text, level=1):
    paragraph = document.add_heading(text, level=level)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    paragraph.paragraph_format.space_after = Pt(5)
    return paragraph


def add_paragraph(document, text='', *, bold_lead=None):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.1
    if bold_lead and text.startswith(bold_lead):
        lead_run = paragraph.add_run(bold_lead)
        lead_run.bold = True
        paragraph.add_run(text[len(bold_lead):])
    else:
        paragraph.add_run(text)
    return paragraph


def add_bullets(document, items):
    for item in items:
        paragraph = document.add_paragraph(style='List Bullet')
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.paragraph_format.line_spacing = 1.08
        if isinstance(item, tuple):
            lead, rest = item
            run = paragraph.add_run(lead)
            run.bold = True
            paragraph.add_run(rest)
        else:
            paragraph.add_run(item)


def add_numbered(document, items):
    # Use explicit numbering so every independent workflow starts at 1.
    # Word's built-in List Number style otherwise continues the same sequence
    # across unrelated sections when the document is generated programmatically.
    for index, item in enumerate(items, start=1):
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.28)
        paragraph.paragraph_format.first_line_indent = Inches(-0.28)
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.paragraph_format.line_spacing = 1.08
        paragraph.add_run(f'{index}.  ')
        if isinstance(item, tuple):
            lead, rest = item
            run = paragraph.add_run(lead)
            run.bold = True
            paragraph.add_run(rest)
        else:
            paragraph.add_run(item)


def add_page_number_footer(section):
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.add_run('SpendWise project guide')
    tab = OxmlElement('w:ptab')
    for attribute, value in (
        ('alignment', 'right'),
        ('relativeTo', 'margin'),
        ('leader', 'none'),
    ):
        tab.set(qn(f'w:{attribute}'), value)
    paragraph.add_run()._r.append(tab)
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    paragraph._p.append(field)
    for run in paragraph.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string('666666')


def configure_document(document):
    section = document.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    add_page_number_footer(section)

    styles = document.styles
    for style_name in (
        'Normal',
        'Title',
        'Subtitle',
        'Heading 1',
        'Heading 2',
        'Heading 3',
        'List Bullet',
        'List Number',
        'Footer',
    ):
        style = styles[style_name]
        style.font.name = 'Times New Roman'

    normal = styles['Normal']
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor.from_string(BLACK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    title = styles['Title']
    title.font.size = Pt(19)
    title.font.bold = True
    title.font.color.rgb = RGBColor.from_string(BLACK)
    title.paragraph_format.space_after = Pt(8)
    for border in title.element.xpath('./w:pPr/w:pBdr/w:bottom'):
        border.set(qn('w:val'), 'nil')

    subtitle = styles['Subtitle']
    subtitle.font.size = Pt(12)
    subtitle.font.italic = True
    subtitle.font.color.rgb = RGBColor.from_string('555555')

    h1 = styles['Heading 1']
    h1.font.size = Pt(15)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor.from_string(BLACK)
    h1.paragraph_format.keep_with_next = True

    h2 = styles['Heading 2']
    h2.font.size = Pt(13)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor.from_string(BLACK)
    h2.paragraph_format.keep_with_next = True

    h3 = styles['Heading 3']
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor.from_string(BLACK)
    h3.paragraph_format.keep_with_next = True

    for style_name in ('List Bullet', 'List Number'):
        styles[style_name].font.size = Pt(11.5)

    document.core_properties.title = (
        'SpendWise: Plain-Language Project and Technical Guide'
    )
    document.core_properties.subject = (
        'Current implementation through splash, onboarding, and Firebase authentication'
    )
    document.core_properties.keywords = (
        'SpendWise, Flutter, Firebase Authentication, onboarding, mobile architecture'
    )


def build_document():
    document = Document()
    configure_document(document)

    title = document.add_paragraph(style='Title')
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run('SpendWise: Plain-Language Project and Technical Guide')
    subtitle = document.add_paragraph(style='Subtitle')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(
        'Current implementation through splash, onboarding, and Firebase email/password authentication'
    )
    document.add_paragraph()
    metadata = add_table(
        document,
        ['Document item', 'Details'],
        [
            ('Prepared for', 'Project team, supervisors, reviewers, and non-technical readers'),
            ('Prepared on', '2 December 2026'),
            ('Application', 'SpendWise personal finance mobile application'),
            ('Current platform focus', 'Android, built with Flutter and Dart'),
            ('Current milestone', 'First-run experience and account authentication'),
        ],
        widths=[2.0, 5.0],
    )
    metadata.rows[0].cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    document.add_paragraph()
    opening = document.add_paragraph()
    opening.alignment = WD_ALIGN_PARAGRAPH.CENTER
    opening.paragraph_format.space_before = Pt(10)
    opening.paragraph_format.space_after = Pt(0)
    run = opening.add_run(
        'This guide explains what SpendWise is, what already works, how it works, '
        'what remains unfinished, and how the technical parts support the user experience.'
    )
    run.bold = True
    run.font.size = Pt(12)
    document.add_page_break()

    add_heading(document, '1. Start here: the complete picture', level=1)
    add_paragraph(
        document,
        'SpendWise is being built as a personal finance application for individual users. '
        'Its final purpose is to help a person record income and expenses, manage budgets '
        'and savings goals, understand spending patterns, and decide whether a planned '
        'purchase is affordable. Entries will be added manually. The intended first version '
        'will not connect directly to bank accounts and will not process payments.',
    )
    add_paragraph(
        document,
        'The work completed so far is the front door of that larger product. The app now '
        'introduces itself through a splash screen and three onboarding screens, lets a user '
        'create an account or sign in with email and password through Firebase Authentication, '
        'supports password-reset emails, remembers whether onboarding has already been seen, '
        'restores an existing login session, protects signed-in routes, and allows sign-out.',
    )
    add_paragraph(
        document,
        'The finance dashboard, transaction records, budgets, reports, Cloud Functions, '
        'PostgreSQL data, notifications, forecasts, and spending advisor are not implemented '
        'yet. Dependencies and architectural boundaries are prepared for several of these '
        'later modules, but prepared is not the same as working.',
    )

    add_heading(document, 'Current status at a glance', level=2)
    add_status_table(
        document,
        [
            ('Splash and branding', 'Working', 'Animated branded startup screen.'),
            ('Onboarding', 'Working', 'Three pages explain tracking, budgets, and future guidance.'),
            ('Account creation', 'Working', 'Creates a Firebase email/password account and saves a display name.'),
            ('Sign-in and session restore', 'Working', 'Authenticates with Firebase and restores returning sessions.'),
            ('Password reset', 'Working', 'Requests a Firebase password-reset email with privacy-safe messaging.'),
            ('Protected signed-in destination', 'Working', 'Authenticated users reach a temporary protected home screen.'),
            ('Cloud Functions integration', 'Prepared', 'The package is installed; no callable function is invoked yet.'),
            ('PostgreSQL data', 'Not built', 'No direct or indirect PostgreSQL data operation exists yet.'),
            ('Finance modules', 'Not built', 'Transactions, budgets, reports, and advisor features come next.'),
        ],
    )

    add_heading(document, 'How to read this guide', level=2)
    add_bullets(
        document,
        [
            ('For a non-technical reader: ', 'Sections 2 through 8 explain the product and user experience in ordinary language.'),
            ('For a technical reader: ', 'Sections 9 through 14 explain architecture, packages, files, testing, and setup.'),
            ('For planning: ', 'Sections 15 through 17 separate current limitations, release requirements, and recommended next work.'),
        ],
    )

    add_heading(document, '2. What SpendWise is meant to solve', level=1)
    add_paragraph(
        document,
        'People often know that they spent money but cannot easily explain where it went, '
        'how much remains available, whether they are still within a budget, or whether a '
        'new purchase will cause problems later. SpendWise is meant to turn manually entered '
        'financial records into clear summaries and practical guidance.',
    )
    add_table(
        document,
        ['User need', 'SpendWise response in the final product'],
        [
            ('I need to know where my money went.', 'Record and categorize income and expenses, then show transaction history.'),
            ('I need to avoid overspending.', 'Create monthly and category budgets and show used and remaining amounts.'),
            ('I am saving for something.', 'Track a savings goal and show progress.'),
            ('I want a quick summary.', 'Show income, expenses, savings, and category totals on a dashboard.'),
            ('I want to know what may happen next.', 'Use explainable forecasting when enough historical data exists.'),
            ('Can I afford this purchase?', 'Compare the purchase with remaining budget, expected expenses, and savings goals.'),
        ],
        widths=[2.25, 4.75],
    )
    add_paragraph(
        document,
        'A key product rule is honesty about uncertainty. A new user will not have enough '
        'history for a reliable forecast. In that situation, SpendWise should show basic '
        'summaries and budget-based guidance instead of pretending that a prediction is accurate.',
    )

    add_heading(document, '3. What a user experiences today', level=1)
    add_heading(document, 'The first-launch journey', level=2)
    add_numbered(
        document,
        [
            ('The splash screen appears. ', 'SpendWise displays its logo, colors, and the message “Clarity for every money move.”'),
            ('Three onboarding screens explain the idea. ', 'The first covers income and expense tracking, the second covers budgets and savings, and the third introduces forecasting and spending guidance.'),
            ('The user can move forward, backward, or skip. ', 'Choosing Skip or Get started records that onboarding has been completed.'),
            ('The authentication entry appears. ', 'The user chooses Sign in or Create an account.'),
            ('A successful account action opens a protected screen. ', 'This temporary signed-in screen proves that the session is valid; it is not the final finance dashboard.'),
        ],
    )
    add_heading(document, 'What happens on later launches', level=2)
    add_table(
        document,
        ['Situation', 'Automatic destination'],
        [
            ('Onboarding has not been completed.', 'Onboarding screens.'),
            ('Onboarding is complete, but the user is signed out.', 'Authentication entry screen.'),
            ('Onboarding is complete and a Firebase session exists.', 'Protected signed-in screen.'),
            ('A signed-out user tries to open the protected screen.', 'Authentication entry screen.'),
            ('A signed-in user tries to open a sign-in or sign-up screen.', 'Protected signed-in screen.'),
        ],
        widths=[3.65, 3.35],
    )

    add_heading(document, '4. Splash screen and onboarding explained', level=1)
    add_heading(document, 'Why a splash screen exists', level=2)
    add_paragraph(
        document,
        'The splash screen is a short branded opening, currently displayed for about 2.4 seconds. '
        'It gives the application a recognizable identity while the app prepares the next route. '
        'The animation is decorative; the important decision happens afterward when the router '
        'checks onboarding and authentication state.',
    )
    add_heading(document, 'What each onboarding page teaches', level=2)
    add_table(
        document,
        ['Page', 'Main message', 'Features previewed'],
        [
            ('1. Know your flow', 'See every money movement clearly.', 'Quick income/expense entries and categories.'),
            ('2. Plan with purpose', 'Treat budgets as visible progress.', 'Budget alerts and savings goals.'),
            ('3. Look ahead', 'Make decisions with more confidence.', 'Forecasts and a spending advisor.'),
        ],
        widths=[1.6, 2.65, 2.75],
    )
    add_paragraph(
        document,
        'The onboarding interface uses a PageView, animated illustrations, progress indicators, '
        'a Next button, a Back button after the first page, and a Skip option before the last page. '
        'The design uses violet, mint, amber, and coral accents with large areas of empty space so '
        'the screens remain eye-catching without becoming crowded.',
    )
    add_heading(document, 'How the app remembers onboarding', level=2)
    add_paragraph(
        document,
        'A small local preference named “has_completed_onboarding” is stored on the device using '
        'SharedPreferences. This value does not contain financial information or a password. It '
        'only answers a simple question: has this installation already shown the introduction?',
    )

    add_heading(document, '5. Account creation explained', level=1)
    add_paragraph(
        document,
        'Account creation is now real, not a visual placeholder. The form asks for a full name, '
        'email address, password, and password confirmation. It validates the information before '
        'sending a request to Firebase Authentication.',
    )
    add_heading(document, 'Step-by-step sign-up flow', level=2)
    add_numbered(
        document,
        [
            ('The user enters a full name. ', 'The name must contain at least two characters and no more than 60.'),
            ('The user enters an email address. ', 'The app checks the general email format before contacting Firebase.'),
            ('The user creates a password. ', 'SpendWise requires at least eight characters, one uppercase letter, one lowercase letter, and one number.'),
            ('The user confirms the password. ', 'Both password fields must match.'),
            ('The app normalizes the email. ', 'Leading and trailing spaces are removed and the email is converted to lowercase.'),
            ('Firebase creates the account. ', 'Firebase Authentication securely manages the credential and returns an authenticated user session.'),
            ('SpendWise updates the Firebase display name. ', 'A temporary failure in this optional profile update does not invalidate an account that Firebase already created.'),
            ('The router opens the protected destination. ', 'The temporary home screen confirms that authentication succeeded.'),
        ],
    )
    add_heading(document, 'Common sign-up errors', level=2)
    add_table(
        document,
        ['Situation', 'Message shown to the user'],
        [
            ('The email is already registered.', 'An account already exists for this email. Try signing in instead.'),
            ('Firebase considers the password weak.', 'Choose a stronger password and try again.'),
            ('The email format is invalid.', 'Enter a valid email address.'),
            ('The device cannot reach Firebase.', 'Check your internet connection and try again.'),
            ('Email/password authentication is disabled in Firebase.', 'Email and password sign-in is not enabled for this Firebase project.'),
            ('An unknown problem occurs.', 'Authentication failed. Please try again.'),
        ],
        widths=[3.15, 3.85],
    )

    add_heading(document, '6. Sign-in, password reset, and sign-out', level=1)
    add_heading(document, 'Sign-in', level=2)
    add_paragraph(
        document,
        'The sign-in form accepts an email and password. The email is normalized in the same way '
        'as sign-up. Firebase checks the credential. SpendWise intentionally uses one general '
        'message for an unknown email, wrong password, or invalid credential: “The email or '
        'password is incorrect.” This avoids revealing which email addresses have accounts.',
    )
    add_heading(document, 'Password reset', level=2)
    add_numbered(
        document,
        [
            'The user selects Forgot password on the sign-in screen.',
            'The reset screen is prefilled with the email when one was already entered.',
            'The app validates the email and asks Firebase to send a reset link.',
            'The confirmation always says that a link will arrive if an account exists. This privacy measure prevents someone from using the form to discover registered users.',
        ],
    )
    add_heading(document, 'Session restore and sign-out', level=2)
    add_paragraph(
        document,
        'Firebase keeps a signed-in session on the device. On a later launch, SpendWise reads the '
        'current Firebase user and sends an authenticated user directly to the protected route. '
        'The account menu on the temporary home screen includes Sign out. Signing out clears the '
        'Firebase session and returns the user to the authentication entry.',
    )

    add_heading(document, '7. What happens to a password', level=1)
    add_paragraph(
        document,
        'SpendWise does not store a password in SharedPreferences, PostgreSQL, a Dart model, or an '
        'application log. The password exists briefly in the form controller while the user is '
        'submitting it to the Firebase SDK. Firebase Authentication is responsible for secure '
        'credential handling and password storage.',
    )
    add_numbered(
        document,
        [
            ('The user types into an obscured field. ', 'The interface shows dots instead of the password, with an optional visibility button.'),
            ('The Flutter app validates basic strength. ', 'This prevents avoidable weak or incomplete submissions.'),
            ('The Firebase SDK sends the credential to Firebase. ', 'The application does not write the password into its own database.'),
            ('Firebase returns an authenticated session. ', 'The app receives user identity and session state, not a readable stored password.'),
            ('Future backend calls should use the Firebase identity token. ', 'Cloud Functions should verify the caller’s authenticated identity instead of receiving the password.'),
        ],
    )
    add_paragraph(
        document,
        'Important limitation: the current application does not yet enforce email verification. '
        'It also does not yet provide in-app password change, account deletion, or device/session '
        'management. These are separate security features for later milestones.',
    )

    add_heading(document, '8. The system architecture in ordinary language', level=1)
    add_paragraph(
        document,
        'Think of the planned system as an office with controlled access. The Flutter application '
        'is the front desk that the user sees. Firebase Authentication is the identity desk that '
        'checks who the user is. Cloud Functions will be trusted staff who can perform approved '
        'operations. PostgreSQL will be the locked filing cabinet that stores financial records. '
        'The visitor does not open the filing cabinet directly.',
    )
    add_table(
        document,
        ['Layer', 'Plain-language role', 'Current state'],
        [
            ('Flutter mobile app', 'Screens, forms, navigation, validation, and visual feedback.', 'Working for first-run and authentication flows.'),
            ('Firebase Authentication', 'Creates identities, checks credentials, maintains sessions, and sends reset emails.', 'Working in application code; console provider must be enabled.'),
            ('Firebase Cloud Functions', 'Future trusted API boundary between the app and server-side operations.', 'Dependency installed; no function is called yet.'),
            ('PostgreSQL', 'Future database for profiles and personal finance records.', 'No current connection or data operation.'),
            ('Machine-learning services', 'Future forecasts and unusual-spending checks using historical data.', 'Not implemented.'),
        ],
        widths=[1.75, 3.35, 1.9],
    )
    add_heading(document, 'The allowed data path', level=2)
    add_numbered(
        document,
        [
            'The user performs an action in the Flutter app.',
            'Firebase Authentication establishes who the user is.',
            'The Flutter app will call a named Firebase Cloud Function for financial operations.',
            'The Cloud Function will verify the authenticated caller and validate the request.',
            'Only the Cloud Function will read or write PostgreSQL.',
            'The Cloud Function will return an approved result to the app.',
        ],
    )
    add_paragraph(
        document,
        'There must be no direct PostgreSQL password or connection string inside the mobile app. '
        'A mobile application can be inspected by its owner, so any database credential placed '
        'inside it should be considered exposed. Server credentials belong only in the secure '
        'Cloud Functions environment.',
    )

    add_heading(document, '9. Technical architecture for developers', level=1)
    add_paragraph(
        document,
        'The project uses a feature-oriented Flutter structure. Shared application concerns live '
        'under app and core. User-facing capabilities live under features. Authentication is '
        'separated into domain contracts, a Firebase data implementation, and presentation screens.',
    )
    add_table(
        document,
        ['Technical part', 'Responsibility'],
        [
            ('main.dart', 'Initializes Flutter, Firebase, SharedPreferences, Riverpod, and the root application.'),
            ('SpendWiseApp', 'Creates MaterialApp.router with the common theme and router.'),
            ('GoRouter', 'Defines routes and redirects based on onboarding completion and authentication state.'),
            ('Riverpod providers', 'Supply SharedPreferences, FirebaseAuth, and the AuthRepository so dependencies can be replaced in tests.'),
            ('AuthRepository interface', 'Defines sign-in, sign-up, reset, sign-out, current user, and auth-state stream without tying UI to Firebase.'),
            ('FirebaseAuthRepository', 'Implements the interface with FirebaseAuth and maps Firebase errors into readable failures.'),
            ('AuthUser', 'Small application-owned user model containing ID, email, display name, and verification status.'),
            ('SharedPreferences', 'Stores only the local onboarding-completed flag.'),
            ('Reusable auth widgets', 'Provide consistent scaffolding, text fields, error banners, and password requirement indicators.'),
        ],
        widths=[2.05, 4.95],
    )

    add_heading(document, 'Why a repository exists', level=2)
    add_paragraph(
        document,
        'The screens do not call FirebaseAuth directly. They ask an AuthRepository to perform an '
        'action. This extra layer has practical value: Firebase-specific code stays in one place, '
        'error messages stay consistent, tests can replace Firebase with a fake implementation, '
        'and a later backend synchronization step can be added without rewriting every screen.',
    )
    add_heading(document, 'Why routes listen to authentication state', level=2)
    add_paragraph(
        document,
        'Firebase emits a user-state stream when the session changes. GoRouter listens to that '
        'stream. If a session starts, authentication screens redirect to the protected route. If '
        'a session ends, the protected route redirects to authentication. This prevents the user '
        'interface from relying only on which button was pressed.',
    )

    add_heading(document, '10. Packages and what they are for', level=1)
    add_table(
        document,
        ['Package', 'Use now or later', 'Purpose'],
        [
            ('firebase_core', 'Used now', 'Starts Firebase before authentication is used.'),
            ('firebase_auth', 'Used now', 'Email/password registration, sign-in, sessions, reset email, and sign-out.'),
            ('cloud_functions', 'Later', 'Will call trusted Firebase Cloud Functions.'),
            ('firebase_app_check', 'Later', 'Can help protect Firebase resources after activation and enforcement.'),
            ('flutter_riverpod', 'Used now', 'Dependency injection for storage, authentication, and routing.'),
            ('go_router', 'Used now', 'Declarative routes and authentication redirects.'),
            ('flutter_animate', 'Used now', 'Splash, onboarding, and auth-entry motion.'),
            ('shared_preferences', 'Used now', 'Stores the onboarding-completed flag locally.'),
            ('freezed_annotation and freezed', 'Later', 'Generate immutable domain and data models.'),
            ('json_annotation and json_serializable', 'Later', 'Convert typed models to and from Cloud Function payloads.'),
            ('intl', 'Later', 'Currency, number, and date formatting.'),
            ('fl_chart', 'Later', 'Financial charts and reports.'),
            ('build_runner', 'Later', 'Runs code generators for models.'),
            ('mocktail and integration_test', 'Prepared for testing', 'Mocks and larger end-to-end tests.'),
        ],
        widths=[2.15, 1.4, 3.45],
    )
    add_paragraph(
        document,
        'No Firestore package is included. No direct PostgreSQL library is included. No FastAPI '
        'client is included. This matches the current decision that Flutter will use Firebase '
        'Authentication and callable Cloud Functions, while PostgreSQL remains behind the server boundary.',
    )

    add_heading(document, '11. Important source files', level=1)
    add_table(
        document,
        ['File', 'What a developer will find there'],
        [
            ('lib/main.dart', 'Firebase and local-storage initialization plus ProviderScope.'),
            ('lib/app/router/app_router.dart', 'Route definitions, session redirects, and first-launch decisions.'),
            ('lib/core/storage/onboarding_storage.dart', 'Local onboarding-completed preference.'),
            ('lib/core/theme/app_theme.dart', 'Shared Material theme and typography.'),
            ('lib/features/splash/presentation/splash_screen.dart', 'Animated startup experience.'),
            ('lib/features/onboarding/presentation/onboarding_screen.dart', 'Three-page onboarding navigation and completion.'),
            ('lib/features/auth/domain/auth_repository.dart', 'Authentication contract used by the UI.'),
            ('lib/features/auth/data/firebase_auth_repository.dart', 'Firebase operations, normalization, and error mapping.'),
            ('lib/features/auth/domain/auth_validators.dart', 'Name, email, password, and confirmation rules.'),
            ('lib/features/auth/presentation/sign_in_screen.dart', 'Sign-in form and forgot-password navigation.'),
            ('lib/features/auth/presentation/sign_up_screen.dart', 'Registration form, requirements, and Firebase submission.'),
            ('lib/features/auth/presentation/forgot_password_screen.dart', 'Privacy-safe reset-email workflow.'),
            ('lib/features/home/presentation/authenticated_home_screen.dart', 'Temporary protected destination and sign-out menu.'),
            ('test/widget_test.dart', 'Automated first-run and authentication behavior tests.'),
        ],
        widths=[3.25, 3.75],
    )

    add_heading(document, '12. Security and privacy decisions already made', level=1)
    add_bullets(
        document,
        [
            ('No password storage in the app: ', 'Passwords are submitted through Firebase Authentication and are not saved in local preferences or PostgreSQL.'),
            ('Generic sign-in failures: ', 'Incorrect email and incorrect password share one message, reducing account discovery.'),
            ('Generic reset confirmation: ', 'The app does not reveal whether a reset email belongs to a registered account.'),
            ('Email normalization: ', 'Trimming and lowercasing reduces duplicate-looking credentials and user mistakes.'),
            ('Protected navigation: ', 'Signed-out users cannot remain on the protected route; signed-in users do not remain on auth forms.'),
            ('No database secret in Flutter: ', 'PostgreSQL credentials are reserved for Cloud Functions.'),
            ('No financial data in SharedPreferences: ', 'Only the onboarding-completed flag is stored there.'),
            ('No raw Firebase errors shown: ', 'Known error codes are mapped to controlled, understandable messages.'),
        ],
    )
    add_heading(document, 'Security work that is still required', level=2)
    add_bullets(
        document,
        [
            'Activate and enforce Firebase App Check after configuring approved Android providers.',
            'Decide whether email verification is mandatory and enforce the rule consistently.',
            'Define account deletion, financial-data deletion, and retention behavior.',
            'Store PostgreSQL secrets only in the Cloud Functions runtime environment.',
            'Validate Firebase ID tokens and user ownership inside every Cloud Function.',
            'Add Cloud Function input validation, authorization checks, logging, and abuse controls.',
            'Create separate development, test, and production Firebase environments.',
            'Replace debug release signing and the example Android application ID before publication.',
        ],
    )

    add_heading(document, '13. Testing and verification completed', level=1)
    add_paragraph(
        document,
        'The current code has been statically analyzed, exercised with automated tests, checked at '
        'a 390 by 844 logical-pixel mobile viewport, and compiled into an Android debug APK.',
    )
    add_table(
        document,
        ['Automated check', 'What it proves'],
        [
            ('First launch reaches onboarding and then auth.', 'The new-user journey and completion flag work.'),
            ('Returning signed-out user skips onboarding.', 'The local completion preference is respected.'),
            ('Returning signed-in user reaches protected home.', 'Firebase-like session restoration controls routing.'),
            ('Email/password sign-in reaches protected home.', 'The sign-in form, repository call, and route transition work together.'),
            ('Email sign-up creates an authenticated session.', 'All fields, validation, account creation flow, and navigation work.'),
            ('Password reset shows a generic confirmation.', 'Reset flow is functional and privacy-safe.'),
            ('Validator test checks email and password rules.', 'Invalid formats and weak passwords are rejected.'),
        ],
        widths=[3.25, 3.75],
    )
    add_table(
        document,
        ['Verification item', 'Result'],
        [
            ('Flutter version', '3.44.6 stable'),
            ('Dart version', '3.12.2'),
            ('flutter analyze', 'No issues found'),
            ('flutter test', 'Seven tests passed'),
            ('Android debug build', 'Successful'),
            ('Debug APK', 'build/app/outputs/flutter-apk/app-debug.apk'),
        ],
        widths=[2.3, 4.7],
    )
    add_paragraph(
        document,
        'These tests use a fake AuthRepository rather than creating real Firebase users. This is '
        'intentional: tests remain repeatable, fast, and free from accidental account creation. '
        'A separate integration test against a controlled Firebase test project should be added '
        'before production release.',
    )

    add_heading(document, '14. Configuration required outside the code', level=1)
    add_paragraph(
        document,
        'The application code can be correct while Firebase still refuses email/password requests '
        'if the provider is disabled. The Firebase project must be configured separately.',
    )
    add_numbered(
        document,
        [
            'Open the Firebase Console for the SpendWise project.',
            'Open Authentication, then Sign-in method.',
            'Enable Email/Password authentication.',
            'Confirm that the Android application package registered in Firebase matches the app package.',
            'Use a test account to verify registration, sign-in, reset email delivery, session restore, and sign-out on an Android device or emulator.',
        ],
    )
    add_paragraph(
        document,
        'The Android application currently uses the example-style identifier '
        '“com.example.spend_wise,” and the release build is configured with a debug signing key. '
        'Both must be replaced with project-owned production values before store distribution.',
    )

    add_heading(document, '15. What is not implemented yet', level=1)
    add_table(
        document,
        ['Area', 'Current reality'],
        [
            ('User profile database record', 'The display name is stored on the Firebase user only. No PostgreSQL profile row is created.'),
            ('Cloud Function calls', 'No callable Cloud Function name or payload contract has been implemented.'),
            ('Transactions and categories', 'No income or expense creation, editing, deletion, history, search, or filters.'),
            ('Budgets and savings', 'No budget model, calculations, alerts, or savings-goal storage.'),
            ('Dashboard and charts', 'The signed-in destination is a temporary status screen, not the finance dashboard.'),
            ('Notifications', 'No local or push notification behavior.'),
            ('Exports', 'No CSV or PDF financial report export.'),
            ('Forecasting and anomaly detection', 'No moving average, regression, random forest, threshold, or isolation forest implementation.'),
            ('Spending advisor', 'No affordability calculation or advice screen.'),
            ('Production account controls', 'No email verification enforcement, password change, account deletion, or multi-device management.'),
            ('Production delivery', 'No release signing, production package ID, store build, monitoring, or privacy/terms screens.'),
        ],
        widths=[2.25, 4.75],
    )

    add_heading(document, '16. Recommended next implementation sequence', level=1)
    add_numbered(
        document,
        [
            ('Define the Cloud Function contract for user profiles. ', 'Agree on function name, request fields, response fields, errors, and PostgreSQL schema before writing the client call.'),
            ('Create the authenticated profile function. ', 'Verify the Firebase user, insert or update the PostgreSQL profile, and prevent one user from touching another user’s data.'),
            ('Call profile initialization after sign-up. ', 'Keep Firebase account creation and database synchronization resilient to partial failure.'),
            ('Build the application shell. ', 'Replace the temporary protected screen with navigation for Home, Transactions, Budgets, Reports, and Profile.'),
            ('Implement categories and transaction records. ', 'Use integer minor units for money, not floating-point amounts.'),
            ('Implement budgets and savings goals. ', 'Make all totals derive from reliable transaction data.'),
            ('Build the dashboard and charts. ', 'Start with current-month totals and category summaries.'),
            ('Add in-app warnings. ', 'Begin with near-limit and overspending messages before push notifications.'),
            ('Add explainable advisor rules. ', 'Use remaining budget, expected expenses, and remaining savings goal.'),
            ('Add forecasting only after enough data exists. ', 'Compare simple models and show a not-enough-data message when necessary.'),
            ('Complete production hardening. ', 'App Check, environment separation, release identity/signing, privacy controls, monitoring, integration tests, and security review.'),
        ],
    )

    add_heading(document, '17. Questions a non-technical reviewer may ask', level=1)
    qa = [
        ('Is the whole finance app finished?', 'No. The startup, onboarding, and Firebase email/password authentication milestone is complete. Finance data and intelligence modules are still pending.'),
        ('Can a user create a real account?', 'Yes, if Email/Password is enabled in the configured Firebase project and the device has network access.'),
        ('Where is the password stored?', 'Firebase Authentication manages it. SpendWise does not save it in SharedPreferences or PostgreSQL.'),
        ('Does the app already use PostgreSQL?', 'No. The agreed plan is that future Cloud Functions will access PostgreSQL. The mobile app will not connect directly.'),
        ('Does the app use Firestore?', 'No Firestore dependency or Firestore data operation is currently included.'),
        ('Is the protected screen the dashboard?', 'No. It is a temporary destination used to prove that session protection and sign-out work.'),
        ('Is artificial intelligence working?', 'No. The onboarding previews future capabilities, but forecasting and spending advice have not been implemented.'),
        ('Why install future packages now?', 'The dependency file establishes the intended architecture, but the guide labels unused packages clearly so preparation is not mistaken for completion.'),
        ('Can this APK be published now?', 'No. It is a debug build. Production identity, signing, Firebase setup, policies, hardening, and feature work remain.'),
    ]
    for question, answer in qa:
        heading = document.add_paragraph()
        heading.paragraph_format.keep_with_next = True
        heading.paragraph_format.space_before = Pt(5)
        heading.paragraph_format.space_after = Pt(2)
        run = heading.add_run(question)
        run.bold = True
        answer_paragraph = add_paragraph(document, answer)
        answer_paragraph.paragraph_format.left_indent = Inches(0.18)

    add_heading(document, '18. Glossary', level=1)
    add_table(
        document,
        ['Term', 'Meaning in this project'],
        [
            ('Android APK', 'An installable Android application file. The current APK is for debugging, not store release.'),
            ('Authentication', 'The process of proving who a user is.'),
            ('Authorization', 'The process of deciding what an authenticated user may access.'),
            ('Cloud Function', 'Server-side code run in Firebase infrastructure in response to an approved call.'),
            ('Dependency', 'A reusable software package added to the project.'),
            ('Firebase', 'Google’s platform providing the current identity service and future callable functions.'),
            ('Flutter', 'The framework used to build SpendWise screens and Android application code.'),
            ('Dart', 'The programming language used by Flutter.'),
            ('GoRouter', 'The package that chooses and protects application screens.'),
            ('PostgreSQL', 'The planned relational database for profiles and financial records.'),
            ('Provider or Riverpod provider', 'A controlled way to supply services to screens and replace them in tests.'),
            ('Repository', 'An interface between user-interface code and an external service such as Firebase.'),
            ('Session', 'The remembered signed-in state after successful authentication.'),
            ('SharedPreferences', 'Simple local key-value storage used only for the onboarding flag.'),
            ('Validation', 'Checks performed before data is submitted, such as email format or password strength.'),
            ('Viewport', 'The logical screen size used to check responsive layout.'),
        ],
        widths=[1.95, 5.05],
    )

    add_heading(document, '19. Information basis', level=1)
    add_paragraph(
        document,
        'This guide reconciles the original SpendWise proposal and meeting discussion guide with '
        'the current source code. The user’s later architecture decision takes priority where '
        'documents differ: Flutter uses Firebase Authentication and Firebase Cloud Functions, '
        'while PostgreSQL is accessed only from Cloud Functions. FastAPI is not part of the '
        'current mobile integration plan.',
    )
    add_bullets(
        document,
        [
            'SpendWise Meeting Discussion Guide, supplied DOCX.',
            'SPENDWISE FYP PROPOSAL 2023-27, supplied PDF.',
            'Current spend_wise Flutter source code and pubspec dependency file.',
            'Current automated test suite and successful Android debug build.',
            'DirtConnect authentication code, used only as a reference for interaction, validation, and Firebase error-handling patterns.',
        ],
    )
    add_paragraph(
        document,
        'The source code remains the final authority for what is implemented. A feature described '
        'in a proposal, onboarding illustration, package list, or roadmap must not be reported as '
        'working unless corresponding code and verification exist.',
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT)
    print(OUTPUT)


if __name__ == '__main__':
    build_document()
