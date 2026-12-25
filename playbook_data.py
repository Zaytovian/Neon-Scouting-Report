"""Formation mix (plays per formation) for every Madden 27 team playbook.

Source: madden.tools team playbook pages, pulled Dec 24 2026.
Format: team key | side | formation:plays, ...
Team key is the lower-case nickname. Note: madden.tools files the Commanders
book under "redskins", but here it is just "commanders".
"""

# Your own books. Change these if you switch playbooks (or set the
# MY_OFF_BOOK / MY_DEF_BOOK environment variables / repo variables).
MY_OFF_BOOK = "bills"
MY_DEF_BOOK = "49ers"

_RAW = """
49ers|off|Singleback:189,I Form:36,Strong I:21,Shotgun:318,Pistol:18,Goal Line:12,Hail Mary:3
49ers|def|4-3:66,3-4:9,5-2:6,4-2-5:33,Nickel:151,Dime:45,Prevent:6,Goal Line:13
bears|off|Singleback:134,I Form:24,Weak I:9,Strong I:12,Shotgun:381,Pistol:24,Goal Line:12,Hail Mary:3
bears|def|4-3:57,4-6:6,3-3-5:21,Nickel:129,Dime:57,Dollar:12,Prevent:6,Goal Line:13
bengals|off|Singleback:63,I Form:11,Shotgun:516,Goal Line:12,Hail Mary:3
bengals|def|3-4:39,4-3:27,Nickel:135,Dime:33,Dollar:12,Prevent:6,Goal Line:13
bills|off|Singleback:113,I Form:33,Strong I:21,Pistol:18,Shotgun:390,Goal Line:13,Hail Mary:3
bills|def|3-4:75,4-3:15,4-4:9,Nickel:168,Dime:66,Prevent:6,Goal Line:13
broncos|off|Singleback:93,Full House:9,I Form:24,Strong I:24,Weak I:9,Pistol:33,Shotgun:351,Goal Line:12,Hail Mary:3
broncos|def|3-4:75,4-3:15,4-4:9,Nickel:168,Dime:66,Prevent:6,Goal Line:13
browns|off|Singleback:121,Split Backs:6,I Form:45,Strong I:21,Weak I:9,Pistol:48,Shotgun:328,Goal Line:12,Hail Mary:3
browns|def|4-3:45,4-6:6,5-2:6,Nickel:138,Dime:54,Dollar:12,Prevent:6,Goal Line:13
buccaneers|off|Singleback:108,I Form:27,Pistol:72,Shotgun:378,Goal Line:12,Hail Mary:3
buccaneers|def|3-4:66,2-5:15,4-4:9,2-4-5:18,Nickel:150,Dime:54,Prevent:6,Goal Line:13
cardinals|off|Singleback:104,I Form:9,Strong I:12,Pistol:96,Shotgun:365,Goal Line:14,Hail Mary:3
cardinals|def|3-4:63,4-3:6,2-4-5:18,3-3-5:45,Nickel:139,Dime:87,Prevent:6,Goal Line:13
chargers|off|Singleback:96,Split T:9,I Form:60,Weak I:6,Pistol:54,Shotgun:354,Goal Line:13,Hail Mary:3
chargers|def|3-4:66,4-3:6,4-6:9,2-4-5:18,Nickel:163,Dime:87,Prevent:6,Goal Line:13
chiefs|off|Singleback:87,I Form:9,Strong I:12,Pistol:18,Shotgun:441,Goal Line:12,Hail Mary:3
chiefs|def|4-3:69,4-6:9,3-3-5:39,4-2-5:42,Nickel:156,Dime:33,Dollar:12,Prevent:6,Goal Line:13
colts|off|Singleback:75,Strong I:21,I Form:27,Pistol:63,Shotgun:393,Goal Line:12,Hail Mary:3
colts|def|3-4:39,4-3:15,2-4-5:18,4-2-5:18,Nickel:117,Dime:87,Dollar:12,Prevent:6,Goal Line:13
commanders|off|Singleback:141,I Form:27,Pistol:66,Shotgun:381,Goal Line:12,Hail Mary:3
commanders|def|3-4:81,4-3:21,2-4-5:18,3-3-5:12,4-2-5:12,Nickel:165,Dime:108,Prevent:6,Goal Line:13
cowboys|off|Singleback:147,I Form:45,Strong I:30,Pistol:39,Shotgun:336,Goal Line:12,Hail Mary:3
cowboys|def|3-4:63,2-5:15,4-3:6,3-3-5:21,Nickel:181,Dime:57,Dollar:12,Prevent:6,Goal Line:13
dolphins|off|Singleback:69,I Form:54,Weak I:6,Pistol:66,Shotgun:376,Goal Line:12,Hail Mary:3
dolphins|def|4-3:36,3-4:18,2-5:15,3-3-5:36,4-2-5:24,Nickel:120,Dime:39,Prevent:6,Goal Line:13
eagles|off|Singleback:89,I Form:42,Strong I:9,Pistol:69,Shotgun:390,Wildcat:6,Goal Line:13,Hail Mary:3
eagles|def|3-4:63,2-5:15,4-3:6,3-3-5:21,Nickel:181,Dime:57,Dollar:12,Prevent:6,Goal Line:13
falcons|off|Singleback:87,I Form:36,Weak I:9,Split Backs:6,Pistol:81,Shotgun:383,Goal Line:12,Hail Mary:3
falcons|def|3-4:54,4-3:6,2-4-5:18,3-3-5:21,Nickel:121,Dime:57,Quarter:15,Prevent:6,Goal Line:13
giants|off|Singleback:87,I Form:12,Pistol:36,Shotgun:456,Goal Line:12,Hail Mary:3
giants|def|3-4:84,2-5:15,4-6:9,Nickel:138,Dime:117,Dollar:12,Prevent:6,Goal Line:13
jaguars|off|Singleback:135,Strong I:12,Shotgun:387,Pistol:48,Goal Line:12,Hail Mary:3
jaguars|def|4-3:33,3-4:15,4-6:6,3-3-5:18,4-2-5:42,Nickel:126,Dime:39,Prevent:6,Goal Line:13
jets|off|Singleback:117,I Form:24,Strong I:39,Weak I:21,Pistol:48,Shotgun:327,Goal Line:12,Hail Mary:3
jets|def|3-4:57,4-3:27,4-4:9,Nickel:132,Dime:81,Dollar:12,Prevent:6,Goal Line:13
lions|off|Singleback:111,Maryland I:21,I Form:48,Strong I:9,Shotgun:371,Goal Line:15,Hail Mary:3
lions|def|4-3:63,3-4:12,Nickel:150,Dime:36,Dollar:12,Prevent:6,Goal Line:13
packers|off|Singleback:99,I Form:21,Strong I:12,Pistol:57,Shotgun:399,Goal Line:12,Hail Mary:3
packers|def|3-4:63,4-3:6,2-4-5:18,3-3-5:45,Nickel:139,Dime:87,Prevent:6,Goal Line:13
panthers|off|Singleback:114,I Form:9,Strong I:15,Weak I:9,Pistol:63,Shotgun:360,Goal Line:12,Hail Mary:3
panthers|def|3-4:75,4-3:24,3-3-5:36,Nickel:166,Dime:75,Prevent:6,Goal Line:13
patriots|off|Singleback:105,I Form:63,Strong I:15,Weak I:6,Pistol:24,Shotgun:383,Goal Line:13,Hail Mary:3
patriots|def|3-4:63,4-3:42,5-2:6,Nickel:138,Dime:63,Prevent:6,Goal Line:13
raiders|off|Singleback:105,Split T:6,I Form:45,Weak I:21,Shotgun:381,Pistol:36,Goal Line:12,Hail Mary:3
raiders|def|4-3:30,3-4:33,4-4:9,2-4-5:18,Nickel:144,Dime:75,Prevent:6,Goal Line:13
rams|off|Singleback:201,I Form:18,Shotgun:342,Pistol:24,Goal Line:12,Hail Mary:3
rams|def|3-4:63,4-3:6,2-4-5:18,3-3-5:21,Nickel:123,Dime:72,Quarter:15,Prevent:6,Goal Line:13
ravens|off|Singleback:80,I Form:45,Strong I:21,Pistol:69,Shotgun:357,Goal Line:13,Hail Mary:3
ravens|def|3-4:63,4-3:30,4-4:9,Nickel:163,Dime:96,Quarter:6,Prevent:6,Goal Line:13
saints|off|Singleback:60,I Form:39,Strong I:18,Pistol:36,Shotgun:429,Wildcat:3,Goal Line:12,Hail Mary:3
saints|def|3-4:54,4-3:6,4-4:9,3-3-5:21,Nickel:148,Dime:75,Dollar:12,Prevent:6,Goal Line:13
seahawks|off|Singleback:135,I Form:54,Weak I:30,Shotgun:348,Goal Line:13,Hail Mary:3
seahawks|def|3-4:66,4-3:39,2-5:15,4-4:9,2-4-5:18,3-3-5:18,Nickel:147,Dime:87,Quarter:6,Prevent:6,Goal Line:13
steelers|off|Singleback:99,I Form:27,Weak I:12,Strong I:12,Shotgun:414,Goal Line:13,Hail Mary:3
steelers|def|3-4:60,4-3:12,Nickel:132,Dime:90,Prevent:6,Goal Line:13
texans|off|Singleback:114,I Form:39,Strong I:18,Shotgun:396,Goal Line:12,Hail Mary:3
texans|def|4-3:48,5-2:6,4-2-5:60,Nickel:139,Dime:36,Prevent:6,Goal Line:13
titans|off|Singleback:87,I Form:27,Shotgun:426,Pistol:36,Split T:9,Wildcat:3,Goal Line:12,Hail Mary:3
titans|def|4-3:66,3-4:9,4-6:9,4-2-5:33,Nickel:151,Dime:45,Prevent:6,Goal Line:13
vikings|off|Singleback:141,I Form:29,Strong I:15,Weak I:24,Pistol:15,Shotgun:369,Goal Line:12,Hail Mary:3
vikings|def|3-4:81,4-3:21,2-4-5:18,3-3-5:12,4-2-5:12,Nickel:165,Dime:108,Prevent:6,Goal Line:13
"""

BOOKS = {}
for _line in _RAW.strip().splitlines():
    _team, _side, _mix = _line.split("|")
    BOOKS.setdefault(_team, {})[_side] = {
        k: int(v) for k, v in (x.rsplit(":", 1) for x in _mix.split(","))}


def mix(team, side):
    """Return {formation: share_percent} for a team's book, or None."""
    book = BOOKS.get(team.lower().replace(" ", ""), {}).get(side)
    if not book:
        return None
    total = sum(book.values())
    return {k: 100 * v / total for k, v in book.items()}
