"""Builds the Google Sheet to import: data/finexplorer_Google_Sheet.xlsx (tabs Content, Log, Settings, How to)."""
import os, sys, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import content as C

rows = [C.item_to_row(i) for i in C.bank_items()]
wb = Workbook(); ws = wb.active; ws.title = 'Content'
HEAD = Font(name='Arial', bold=True, color='FFFFFF'); BODY = Font(name='Arial', size=10)
FILL_H = PatternFill('solid', fgColor='12324A'); FILL_EDIT = PatternFill('solid', fgColor='EAF7F1'); FILL_AUTO = PatternFill('solid', fgColor='EEEEF2')
EDIT = {'Date', 'Slot', 'Topic', 'Title', 'Hook', 'Script', 'Visuals', 'Takeaway', 'Source', 'Thumbnail Text', 'Notes'}
AUTO = {'Day', 'Publish At', 'Status', 'Video Link', 'Video File ID', 'Thumbnail Link', 'Cover Link', 'Subtitles Link',
        'YouTube ID', 'YouTube Status', 'Last Error', 'Updated At'}
WIDTH = {'ID': 9, 'Date': 12, 'Day': 6, 'Slot': 7, 'Publish At': 22, 'Topic': 14, 'Title': 30, 'Hook': 40, 'Script': 70, 'Visuals': 44,
         'Takeaway': 44, 'Source': 36, 'YT Description': 44, 'IG Caption': 44, 'YT Title': 44}
NOTES = {
    'Date': 'YYYY-MM-DD. Change it to move the video to another day.',
    'Slot': 'Time in India (HH:MM). YouTube publishes at this time.',
    'Script': 'One sentence per line (Alt+Enter for a new line). {Curly brackets} highlight a word in the subtitles.',
    'Visuals': 'One visual per script line, same order. chain:5 | chain:break | block | network | coin:BTC | wallet | keys | seed | lock | '
               'tx:Alice>Bob:0.1 BTC | count:21000000|Label | halving | candles:one/green/red/wick/up/down/range/breakout | '
               'line:up/down/volatile/flat/depeg/supply/cycle/dca/rug/liquidation/unlock | bars:A=1,B=2 | pie:A=1,B=2 | '
               'compare:Left;point;point|Right;point;point | list:a;b;c | warn:text | scale:A|B | gauge:0-100 | book | '
               'layers:Layer 1|Layer 2 | formula:text | lever:10 | mine | stake | contract | text:BIG|small',
    'Takeaway': 'One sentence shown on the Key takeaway card and spoken at the end.',
    'Status': 'PENDING, QUEUED, READY, UPLOADED, FAILED, BLOCKED. Type RETRY to make the video again on the next run.',
}
for c, h in enumerate(C.COLUMNS, 1):
    cell = ws.cell(1, c, h); cell.font = HEAD; cell.fill = FILL_H; cell.alignment = Alignment(vertical='center', wrap_text=True)
    if h in NOTES: cell.comment = Comment(NOTES[h], 'Setup')
    ws.column_dimensions[cell.column_letter].width = WIDTH.get(h, 16)
for r, row in enumerate(rows, 2):
    for c, h in enumerate(C.COLUMNS, 1):
        cell = ws.cell(r, c, row[h]); cell.font = BODY; cell.number_format = '@'
        cell.alignment = Alignment(vertical='top', wrap_text=h in ('Script', 'Visuals', 'Hook', 'Takeaway', 'YT Description', 'IG Caption'))
        if h in EDIT: cell.fill = FILL_EDIT
        elif h in AUTO: cell.fill = FILL_AUTO
    ws.row_dimensions[r].height = 120
ws.freeze_panes = 'C2'; ws.auto_filter.ref = f'A1:{ws.cell(1, len(C.COLUMNS)).column_letter}{len(rows) + 1}'
lg = wb.create_sheet('Log'); lg.append(['Time', 'ID', 'Event', 'Detail'])
for c in lg[1]: c.font = HEAD; c.fill = FILL_H
for k, w in zip('ABCD', (20, 10, 22, 90)): lg.column_dimensions[k].width = w

st = wb.create_sheet('Settings'); st.append(['Key', 'Value', 'What it does'])
for c in st[1]: c.font = HEAD; c.fill = FILL_H
SET = [('API_KEY', '', 'Filled by setup(). Copy it into the GitHub secret APPS_SCRIPT_KEY.'),
       ('APP_PIN', '', 'Choose a 4 to 8 digit PIN for the mobile app page.'),
       ('CHANNEL_NAME', 'finexplorer', 'Shown at the top of every video.'),
       ('VOICE', 'am_michael', 'Narrator voice: am_michael, am_adam, bm_george, af_heart, af_bella, bf_emma.'),
       ('VOICE_SPEED', '0.92', 'Speaking speed 0.8 to 1.2. Lower = longer videos.'),
       ('DRIVE_FOLDER', 'finexplorer Videos', 'Drive folder for finished videos.'),
       ('TIMEZONE', 'Asia/Kolkata', 'Times in the Slot column use this timezone.'),
       ('YT_CHANNEL_NAME', '', 'Exact YouTube channel name. Uploads to any other channel are refused. Filled by checkYoutubeChannel().'),
       ('YT_CLIENT_ID', '', 'OAuth client ID from Google Cloud (lets you pick the right channel). Then run connectYoutube().'),
       ('YT_CLIENT_SECRET', '', 'OAuth client secret from Google Cloud.'),
       ('YT_AUTO_UPLOAD', 'TRUE', 'TRUE = upload each ready video to YouTube, scheduled at its time.'),
       ('YT_MODE', 'scheduled', 'scheduled, private or unlisted.'),
       ('YT_CATEGORY_ID', '27', '27 = Education, 22 = People & Blogs.'),
       ('GITHUB_REPO', '', 'For Generate now: yourname/finexplorer'),
       ('GITHUB_TOKEN', '', 'Fine-grained token for this repo only, Actions: Read and write. Never paste it in chat.'),
       ('GITHUB_BRANCH', 'main', 'Branch the workflow runs on.'),
       ('IG_AUTO_POST', 'FALSE', 'TRUE = post to Instagram at the slot time (after connectInstagram).'),
       ('IG_TOKEN', '', 'Instagram token (optional).'), ('IG_USER_ID', '', 'Filled automatically.'), ('IG_USERNAME', '', 'Filled automatically.'),
       ('IG_TOKEN_SET_AT', '', 'Filled automatically.'), ('IG_API_VERSION', 'v24.0', 'Instagram Graph API version.')]
for k, v, d in SET:
    st.append([k, v, d])
for r in st.iter_rows(min_row=2):
    r[1].number_format = '@'
    for c in r: c.font = BODY
for k, w in zip('ABC', (18, 34, 90)): st.column_dimensions[k].width = w

how = wb.create_sheet('How to')
for line in ['Daily', '1. Open the app (Apps Script web app link) and enter the PIN.', '2. Videos upload to YouTube by themselves at the Slot time. Download for Instagram if you want.', '',
             'Changing content', 'Green cells can be edited: Date, Slot, Topic, Title, Hook, Script, Visuals, Takeaway, Source.',
             'Script: one sentence per line. Visuals: one visual per script line, in the same order (see the note on the Visuals header).',
             'If a video was already made and you change the script, tap Make it again in the app, or type RETRY in Status.',
             'New videos: add a row with a new ID (FX-031 ...), a Date, a Slot and the content.', '', 'Grey cells are filled by the system.']:
    how.append([line])
how.column_dimensions['A'].width = 120
for r in how.iter_rows():
    for c in r: c.font = Font(name='Arial', size=11, bold=c.value in ('Daily', 'Changing content'))
out = os.path.join(ROOT, 'data', 'finexplorer_Google_Sheet.xlsx'); wb.save(out); print('saved', out, len(rows), 'rows')
