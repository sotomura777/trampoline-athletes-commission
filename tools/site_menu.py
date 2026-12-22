"""The menu of the site: the bar of the desktop, the bar and the "More" sheet of phones, and the links of the footer.

Which page lives in which group is decided in tools/site_menu.json. A page with "hidden": true in tools/site_pages.json keeps
its address but is in no menu, because its content is still an example.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MENU = json.loads((HERE / 'site_menu.json').read_text(encoding='utf-8'))
MORE_ICON = ('<svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><g fill="none" stroke="currentColor" '
             'stroke-width="2.2" stroke-linecap="round"><path d="M5 7h16M5 13h16M5 19h16"/></g></svg>')


def link(page):
    return f'<a href="#{page["route"]}" data-r="{page["route"]}">{html.escape(page["name"])}</a>'


def links(pages):
    return ''.join(link(page) for page in pages)


def desktop_group(group):
    routes = ','.join(page['route'] for page in group['pages'])
    dot = '<i class="ldot"></i>' if group.get('live_dot') else ''
    return (f'<div class="ng" data-rg="{routes}"><button type="button">{dot}{group["name"]}<i></i></button>'
            f'<div class="dd">{links(group["pages"])}</div></div>')


def desktop():
    groups = ''.join(desktop_group(group) for group in MENU['groups'])
    return f'<nav class="nav">{link({"route": "home", "name": "Home"})}{groups}</nav>'


def phone_group(group):
    """data-tab: the tab of the bar that stays lit on the pages of the group."""
    return f'<div class="mg" data-tab="{group.get("tab", "")}"><small>{group["name"]}</small>{links(group["pages"])}</div>'


def phone_sheet():
    """Every page by group, in two columns: the groups that have a tab in the bar, then the others."""
    with_tab = ''.join(phone_group(group) for group in MENU['groups'] if 'tab' in group)
    others = ''.join(phone_group(group) for group in MENU['groups'] if 'tab' not in group)
    return f'<div class="msheet" id="msheet"><div>{with_tab}</div><div>{others}</div></div>'


def phone_bar(icon):
    """icon: function that draws an approved icon, given its name and size."""
    tabs = ''.join(f'<a href="#{tab["route"]}" data-r="{tab["route"]}"><span class="mi">{icon(tab["icon"], 26)}</span>'
                   f'<span>{tab["name"]}</span></a>' for tab in MENU['phone_tabs'])
    more = f'<a href="#more" class="mmore" role="button"><span class="mi">{MORE_ICON}</span><span>More</span></a>'
    return f'<nav class="mnav">{tabs}{more}</nav>'


def footer():
    return ' · '.join(f'<a class="flink" href="#{page["route"]}">{html.escape(page["name"])}</a>' for page in MENU['footer'])
