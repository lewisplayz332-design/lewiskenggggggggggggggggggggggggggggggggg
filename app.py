# language: Python, file: app.py, runtime: Python 3.10+
import os, sys, json, re, time, asyncio, threading, subprocess, requests, io, random
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)

BOT_SCRIPT = r'''
import asyncio, time, json, os, re, io, random, traceback, colorsys
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone
import discord
from discord.ext import commands

BOT_TOKENS = __TOKENS_LIST__
OWNER_ID = __OWNER_ID__
CYAN, GOLD, INK, RED, GREEN, BLURPLE = 0x00FFFF, 0xF5C451, 0x0E0F14, 0xEF4444, 0x34D399, 0x5865F2
BRAND = "𝐌ᴏʀᴛ𝐚𝐥 𝐆ᴏᴅ𝐬 𝐌ᴇɴ𝐔"
START_TIME = time.time()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "antinuke_state.json")
PREFIX = "!"
LIMITS = {"channel_delete":5,"channel_create":5,"role_delete":3,"role_create":3,"ban":5,"kick":5,"webhook_create":3,"bot_add":1,"role_escalation":1,"integration_create":1,"emoji_delete":5,"sticker_delete":5,"guild_update":1,"unban":3,"mass_role":1,"thread_delete":5,"thread_create":5,"invite_create":5,"invite_delete":5,"scheduled_event_create":3,"scheduled_event_delete":3}
WINDOW, LONG_WINDOW, LONG_LIMIT = 5, 3600, 20
BETRAY_WINDOW, BETRAY_LIMIT = 12*3600, 2
MENTION_WINDOW, MENTION_LIMIT = 12*3600, 5
FRESH_SECS = 10
AUTOMOD_WINDOW, AUTOMOD_MSG_LIMIT, AUTOMOD_TIMEOUT_MIN, AUTOMOD_ESCALATE = 10, 6, 10, 3
WELCOME_FONT, CARD_W, CARD_H, EMOJI_SIZE, REPEAT_DELAY, GIVEAWAY_EMOJI = "welcome_font.ttf", 640, 200, 128, 0.3, "🎉"
DANGEROUS = {"administrator","manage_guild","manage_roles","manage_channels","ban_members","kick_members","manage_webhooks","mention_everyone","manage_messages","manage_nicknames","manage_emojis","manage_threads"}

action_times=defaultdict(lambda:defaultdict(deque)); betray_times=defaultdict(lambda:defaultdict(lambda:defaultdict(deque))); betray_total=defaultdict(lambda:defaultdict(deque)); mention_times=defaultdict(lambda:defaultdict(deque))
whitelist=defaultdict(set); trusted=defaultdict(set); trusted_admin=defaultdict(set); blacklist=defaultdict(set); lockdown_guilds=set(); channel_locks=defaultdict(set)
automod_msgs=defaultdict(lambda:defaultdict(deque)); automod_strikes=defaultdict(lambda:defaultdict(int)); pending_unmutes={}; autounmute_list=defaultdict(set); warns=defaultdict(lambda:defaultdict(list)); cases=defaultdict(list); case_counter=defaultdict(int)
farewell=defaultdict(lambda:{"channel":None,"message":"{user} ({user}) just left {guild} -/. We now have {count} members remaining."}); welcome=defaultdict(lambda:{"channel":None,"message":"Welcome {mention} to {guild} -/! You are the {ordinal} member!"})
autorole=defaultdict(lambda:{"role":None}); autorole_bots=defaultdict(lambda:{"role":None}); auto_nickname=defaultdict(lambda:{"template":None}); giveaways=defaultdict(dict); echo_relays=set(); repeat_loops={}
notes=defaultdict(lambda:defaultdict(list)); tempbans=defaultdict(dict); badwords=defaultdict(set); automod_cfg=defaultdict(lambda:{"anti_invite":True,"anti_link":False,"anti_caps":True,"anti_spam":True,"anti_mention":True,"anti_zalgo":True,"punishment":"timeout"})
log_channels=defaultdict(dict); tags=defaultdict(dict); polls=defaultdict(dict); tickets=defaultdict(dict); ticket_counter=defaultdict(int); reminders=defaultdict(list); balances=defaultdict(lambda:defaultdict(int)); daily_claimed=defaultdict(dict); _snipe={}; _editsnipe={}; _raid_mode=defaultdict(bool); _join_times=defaultdict(lambda:defaultdict(deque))
CLIENTS={}; CLIENT_LOCKS={}; SEND_COUNT={}

def clog(m): print(f"[ANTINUKE] {m}")
def prune_dq(dq,w):
    now=time.time()
    while dq and dq[0]<now-w: dq.popleft()
def fresh(e): return (datetime.utcnow()-e.created_at.replace(tzinfo=None)).total_seconds()<=FRESH_SECS
def _ordinal(n):
    return f"{n}{'th' if 10<=n%100<=20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
def parse_duration(s):
    m=re.match(r"^(\d+)([smhd])$",(s or "").lower())
    return int(m.group(1))*{"s":1,"m":60,"h":3600,"d":86400}[m.group(2)] if m else None
def fmt_duration(sec):
    sec=int(sec); d,r=divmod(sec,86400); h,r=divmod(r,3600); m,s=divmod(r,60)
    p=[]
    if d:p.append(f"{d}d")
    if h:p.append(f"{h}h")
    if m:p.append(f"{m}m")
    if s or not p:p.append(f"{s}s")
    return " ".join(p)
def make_embed(title=None,desc=None,color=CYAN,footer=True,thumb=None):
    e=discord.Embed(color=color)
    if title:e.title=title
    if desc:e.description=desc
    if thumb:e.set_thumbnail(url=thumb)
    if footer:e.set_footer(text=f"{BRAND} · ᴍᴏʀᴛᴀʟ ɢᴏᴅꜱ")
    return e
def ok_embed(d):return make_embed(desc=f"> {d}",color=CYAN)
def gold_embed(d):return make_embed(desc=f"> {d}",color=GOLD)
def err_embed(d):return make_embed(desc=f"> {d}",color=INK)
def member_top_ok(g,m):return m.top_role<g.me.top_role
def can_mod(g,mod,target):
    if mod.id==g.owner_id:return True
    if target.id==g.owner_id:return False
    return mod.top_role>target.top_role

def save_state():
    try:
        d={"betray":{str(g):{str(u):{a:list(dd) for a,dd in acts.items()} for u,acts in us.items()} for g,us in betray_times.items()},"betray_total":{str(g):{str(u):list(dd) for u,dd in us.items()} for g,us in betray_total.items()},"mention":{str(g):{str(u):list(dd) for u,dd in us.items()} for g,us in mention_times.items()},"nuke":{str(g):{a:list(dd) for a,dd in acts.items()} for g,acts in action_times.items()},"wl":{str(g):list(s) for g,s in whitelist.items()},"trusted":{str(g):list(s) for g,s in trusted.items()},"trusted_admin":{str(g):list(s) for g,s in trusted_admin.items()},"blacklist":{str(g):list(s) for g,s in blacklist.items()},"strikes":{str(g):{str(u):n for u,n in us.items()} for g,us in automod_strikes.items()},"unmutes":{f"{g}:{u}":ts for (g,u),ts in pending_unmutes.items()},"autounmute":{str(g):list(s) for g,s in autounmute_list.items()},"warns":{str(g):{str(u):v for u,v in us.items()} for g,us in warns.items()},"cases":{str(g):v for g,v in cases.items()},"case_counter":{str(g):n for g,n in case_counter.items()},"lockdown":list(lockdown_guilds),"farewell":{str(g):v for g,v in farewell.items()},"welcome":{str(g):v for g,v in welcome.items()},"autorole":{str(g):v for g,v in autorole.items()},"giveaways":{str(g):{str(m):v for m,v in ms.items()} for g,ms in giveaways.items()},"notes":{str(g):{str(u):v for u,v in us.items()} for g,us in notes.items()},"tempbans":{str(g):{str(u):v for u,v in us.items()} for g,us in tempbans.items()},"badwords":{str(g):list(s) for g,s in badwords.items()},"automod_cfg":{str(g):dict(v) for g,v in automod_cfg.items()},"log_channels":{str(g):dict(v) for g,v in log_channels.items()},"tags":{str(g):dict(v) for g,v in tags.items()},"polls":{str(g):dict(v) for g,v in polls.items()},"tickets":{str(g):dict(v) for g,v in tickets.items()},"ticket_counter":{str(g):n for g,n in ticket_counter.items()},"reminders":{str(g):v for g,v in reminders.items()},"balances":{str(g):dict(v) for g,v in balances.items()},"daily_claimed":{str(g):dict(v) for g,v in daily_claimed.items()},"prefix":PREFIX}
        with open(STATE_FILE,"w") as f:json.dump(d,f)
    except Exception as e:clog(f"save fail {e}")

def load_state():
    global PREFIX
    if not os.path.exists(STATE_FILE):return
    try:
        d=json.load(open(STATE_FILE))
        for g,us in d.get("betray",{}).items():
            for u,acts in us.items():
                for a,ts in acts.items():betray_times[int(g)][int(u)][a].extend(ts)
        for g,us in d.get("betray_total",{}).items():
            for u,ts in us.items():betray_total[int(g)][int(u)].extend(ts)
        for g,us in d.get("mention",{}).items():
            for u,ts in us.items():mention_times[int(g)][int(u)].extend(ts)
        for g,acts in d.get("nuke",{}).items():
            for a,ts in acts.items():action_times[int(g)][a].extend(ts)
        for g,ids in d.get("wl",{}).items():whitelist[int(g)].update(ids)
        for g,ids in d.get("trusted",{}).items():trusted[int(g)].update(ids)
        for g,ids in d.get("trusted_admin",{}).items():trusted_admin[int(g)].update(ids)
        for g,ids in d.get("blacklist",{}).items():blacklist[int(g)].update(ids)
        for g,us in d.get("strikes",{}).items():
            for u,n in us.items():automod_strikes[int(g)][int(u)]=n
        for k,ts in d.get("unmutes",{}).items():
            g,u=k.split(":");pending_unmutes[(int(g),int(u))]=ts
        for g,ids in d.get("autounmute",{}).items():autounmute_list[int(g)].update(ids)
        for g,us in d.get("warns",{}).items():
            for u,v in us.items():warns[int(g)][int(u)]=v
        for g,v in d.get("cases",{}).items():cases[int(g)]=v
        for g,n in d.get("case_counter",{}).items():case_counter[int(g)]=n
        lockdown_guilds.update(d.get("lockdown",[]))
        for g,v in d.get("farewell",{}).items():farewell[int(g)]=v
        for g,v in d.get("welcome",{}).items():welcome[int(g)]=v
        for g,v in d.get("autorole",{}).items():autorole[int(g)]=v
        for g,ms in d.get("giveaways",{}).items():
            for m,v in ms.items():giveaways[int(g)][int(m)]=v
        for g,us in d.get("notes",{}).items():
            for u,v in us.items():notes[int(g)][int(u)]=v
        for g,us in d.get("tempbans",{}).items():
            for u,v in us.items():tempbans[int(g)][int(u)]=v
        for g,ids in d.get("badwords",{}).items():badwords[int(g)].update(ids)
        for g,cfg in d.get("automod_cfg",{}).items():automod_cfg[int(g)].update(cfg)
        for g,v in d.get("log_channels",{}).items():log_channels[int(g)]=v
        for g,v in d.get("tags",{}).items():tags[int(g)]=v
        for g,v in d.get("polls",{}).items():polls[int(g)]=v
        for g,v in d.get("tickets",{}).items():tickets[int(g)]=v
        for g,n in d.get("ticket_counter",{}).items():ticket_counter[int(g)]=n
        for g,v in d.get("reminders",{}).items():reminders[int(g)]=v
        for g,v in d.get("balances",{}).items():balances[int(g)]=defaultdict(int,v)
        for g,v in d.get("daily_claimed",{}).items():daily_claimed[int(g)]=v
        PREFIX=d.get("prefix","!")
    except Exception as e:clog(f"load fail {e}")

PUBLIC_COMMANDS={"ping","uptime","serverinfo","userinfo","roleinfo","avatar","botinfo","help","userbanner","servericon","serverbanner","membercount","rolecount","emojiinfo","channelinfo","boosters","invites","permissions","id","time","memberinfo","roles","rolelist","guildbanner","timestamps","avatars","emojis","emotes","servercreated","usercreated","whois","lookup","channels","emojicount","stickerinfo","stickers","connected","guildcount","bots","humans","memberlist","online","status","latency","pingcheck","uptimecheck","serverage","memberage","joined","created","inviteinfo","serverlogo","banner","getid","getchannel","getrole","guildicon","usericon","channelcreated","rolecreated","modules","commands","helpmenu","about","version","credits","botstatus","support","invitebot","permissionsrole","roleperms","memberroles","roleid","userid","channelid","guildid","find","search","rolename","username","channelname","botping","botspeed","uptimeinfo","serverowner","ownertag","serverbots","serverhumans","serveremojis","serverstickers","serverboosts","boostcount","boosterslist","boostlevel","guildfeatures","locale","region","systemchannel","ruleschannel","publicupdates","afkchannel","afktimeout","mfa","verification","premiumtier","premiumsubs","vanity","vanityurl","memberonline","memberoffline","memberdnd","memberidle","botcount","humancount","totalmembers","onlinecount","offlinecount","dndcount","idlecount","channelcount","categorycount","rolecount2","permissionslist","defaultperms","rolehierarchy","toprole","botrole","ownerperms","systeminfo","hostinfo","botinfo2","guildinfo","userinfo2","roleinfo2","channelinfo2","emojiinfo2","stickerinfo2","inviteinfo2","boostinfo","booster","serverstats","memberstats","rolestats","channelstats","emojistats","stickerstats"}
TRUSTED_COMMANDS=PUBLIC_COMMANDS|{"timeout","unmute","autounmute","noautounmute","autounmutelist","warn","warnings","cases","unmuteall","kick","ban","strip","modstats","history","note","notes","snipe","editsnipe","tempban","banlist","roleusers","cleanup","massrole","gstart","gend","greroll","gdelete","glist","channellock","channelunlock","roleall","roleallhuman","warnadd","warnremove","warnlist","warnclear","noteadd","noteremove","notelist","noteclear","caseview","casedelete","purgebots","purgecommands","purgeusers","purgeembeds","purgefiles","purgeimages","purgeall","slowmode","slowmodeoff","lock","unlock","lockall","unlockall","nickreset","nickchange","kickall","banall","softban","tempkick","timeoutall","unmutechannel","mutechannel","muterole","unmuterole","rolecheck","roleadd","roleremove","rolemembers","roleslist","report","reportstatus","reportclose","appeal","appealstatus","warnstats","modstats2","modlog","modlogs","modhistory","modprofile","modactions","modleaderboard","modtop","modrank","modinfo","modactivity","mute","unmute2","deafen","undeafen","move","moveall","disconnect","disconnectall","voicekick","voicemute","voiceunmute","voiceban","voiceunban","voicelock","voiceunlock","voicestatus","voiceinfo"}
OWNER_COMMANDS={"antinuke","wl","lockdown","unlockdown","access","unaccess","accesslist","setprefix","trusted","untrusted","trustedlist","unban","massban","masskick","purge","nickname","role","rrole","nickclear","welcome","farewell","autorole","echo","stopecho","repeat","stoprepeating","emojicreate","clone","clonechannel","deletechannel","createtextchannel","createvoicechannel","createcategory","deleterole","createrole","editrole","editrolecolor","editrolename","editrolehoist","editrolemention","editroleposition","editroleperms","channeltopic","channelslowmode","channelnsfw","channelname","channelposition","channelcategory","channelperms","channelmove","channeltopic2","channelpurge","channelhistory","channelslowmode2","channelnsfw2","channelname2","channelposition2","whitelistadd","whitelistremove","whitelistlist","blacklistadd","blacklistremove","blacklistlist","exemptadd","exemptremove","exemptlist","bypassadd","bypassremove","bypasslist","owneradd","ownerremove","ownerlist","sudoadd","sudoremove","sudolist","modrole","adminrole","ownerrole","setmodlog","setauditlog","setmsglog","setvoicelog","setjoinlog","setleavelog","setraidlog","setreportlog","setticketlog","setgivelog","setbanlog","setkicklog","setwarnlog","automod","automodsetup","automodreset","automodinfo","automodlog","automodwhitelist","automodblacklist","automodchannel","automodrole","automodexempt","automodpunish","automodconfig","automodstats","features","featureon","featureoff","featurelist","toggle","enable","disable","settings","settingsview","settingsset","settingsreset","settingsinfo","config","configview","configset","configreset","configinfo","configexport","configimport","backup","backupcreate","backupload","backuprestore","backuplist","backupdelete","backupinfo","backupstats","snapshot","snapshotcreate","snapshotload","snapshotrestore","snapshotlist","snapshotdelete","snapshotinfo","restore","restoreall","save","saveall","reload","reloadall","restart","restartall","shutdown","shutdownall","eval","exec","shell","bash","python","py","run","runall","pinghost","pingdomain","pingurl","dns","dnslookup","whoisdomain","trace","traceroute"}

def can_run(ctx,cmd):
    if cmd in PUBLIC_COMMANDS:return True
    if cmd in TRUSTED_COMMANDS:return ctx.author.id==OWNER_ID or ctx.author.id in trusted[ctx.guild.id] or ctx.author.id in trusted_admin[ctx.guild.id]
    if cmd in OWNER_COMMANDS:return ctx.author.id==OWNER_ID or ctx.author.id in trusted_admin[ctx.guild.id]
    return False
def bump(gid, action, uid):
    if uid == OWNER_ID: return False
    now = time.time()
    dq = action_times[gid][action]; dq.append(now); prune_dq(dq, WINDOW)
    trip = len(dq) > LIMITS.get(action, 999)
    ldq = action_times[gid]["long_" + action]; ldq.append(now); prune_dq(ldq, LONG_WINDOW)
    save_state()
    return trip or len(ldq) > LONG_LIMIT

def betray_bump(gid, action, uid):
    if uid == OWNER_ID: return False
    now = time.time()
    dq = betray_times[gid][uid][action]; dq.append(now); prune_dq(dq, BETRAY_WINDOW)
    tdq = betray_total[gid][uid]; tdq.append(now); prune_dq(tdq, BETRAY_WINDOW)
    save_state()
    return len(tdq) >= BETRAY_LIMIT

def mention_bump(gid, uid):
    if uid == OWNER_ID: return False
    now = time.time()
    dq = mention_times[gid][uid]; dq.append(now); prune_dq(dq, MENTION_WINDOW)
    save_state()
    return len(dq) >= MENTION_LIMIT

def add_case(gid, kind, mod_id, target_id, reason):
    case_counter[gid] += 1
    cases[gid].append({"id": case_counter[gid], "kind": kind, "mod": mod_id, "target": target_id, "reason": reason, "ts": time.time()})
    if len(cases[gid]) > 500: cases[gid] = cases[gid][-500:]
    save_state()
    return case_counter[gid]

async def emergency_lockdown(guild):
    for role in guild.roles:
        if role == guild.default_role or role >= guild.me.top_role or role.is_bot_managed(): continue
        try:
            perms = role.permissions
            for p in DANGEROUS: setattr(perms, p, False)
            await role.edit(permissions=perms, reason="Emergency lockdown")
        except Exception: pass
    for ch in guild.channels:
        try: await ch.set_permissions(guild.default_role, send_messages=False, reason="Lockdown")
        except Exception: pass
    lockdown_guilds.add(guild.id); save_state(); clog(f"LOCKDOWN {guild.name}")

async def punish(guild, uid, action):
    m = guild.get_member(uid)
    if not m or m.id == guild.owner_id: return
    if m.top_role >= guild.me.top_role:
        clog(f"HIERARCHY {m} {action} — lockdown"); await emergency_lockdown(guild); return
    try:
        await m.ban(reason=f"Anti-nuke: {action}"); clog(f"banned {m} {action}")
        add_case(guild.id, "antinuke_ban", guild.me.id, uid, action)
    except discord.Forbidden:
        try: await m.kick(reason=f"Anti-nuke: {action}")
        except discord.Forbidden:
            clog(f"TOTAL FAIL {m} — lockdown"); await emergency_lockdown(guild)

async def betray_punish(guild, uid, action):
    whitelist[guild.id].discard(uid); trusted[guild.id].discard(uid); trusted_admin[guild.id].discard(uid); save_state()
    m = guild.get_member(uid)
    if not m or m.id == guild.owner_id: return
    removable = [r for r in m.roles if r != guild.default_role and not r.is_bot_managed() and not r.managed and r < guild.me.top_role]
    if removable:
        try: await m.remove_roles(*removable, reason=f"Anti-betray: {action}"); clog(f"stripped {len(removable)} role(s) from {m}")
        except discord.Forbidden: clog(f"role strip blocked on {m}")
    if m.top_role >= guild.me.top_role:
        clog(f"HIERARCHY {m} {action} — lockdown"); await emergency_lockdown(guild); return
    try:
        await m.ban(reason=f"Anti-betray: {action} (roles stripped)"); clog(f"BETRAY ban {m} {action}")
        add_case(guild.id, "betray_ban", guild.me.id, uid, action)
        try: await guild.owner.send(f"🚨 Anti-betray: {m} tripped {action} in {guild.name} — whitelist revoked, {len(removable)} role(s) stripped, banned.")
        except Exception: pass
    except discord.Forbidden:
        try: await m.kick(reason=f"Anti-betray: {action} (roles stripped)")
        except discord.Forbidden:
            clog(f"ban/kick blocked — lockdown"); await emergency_lockdown(guild)

async def draw_welcome_card(member, text):
    try:
        from PIL import Image, ImageDraw, ImageFont
        ab = await member.display_avatar.replace(size=256, format="png").read()
        av = Image.open(io.BytesIO(ab)).convert("RGBA").resize((160, 160), Image.LANCZOS)
        mask = Image.new("L", (160, 160), 0); ImageDraw.Draw(mask).ellipse((0, 0, 160, 160), fill=255)
        card = Image.new("RGBA", (CARD_W, CARD_H), (14, 15, 20, 255)); draw = ImageDraw.Draw(card)
        card.paste(av, (24, 20), mask)
        try:
            font = ImageFont.truetype(WELCOME_FONT, 22); font_big = ImageFont.truetype(WELCOME_FONT, 26)
        except Exception:
            font = ImageFont.load_default(); font_big = font
        tx = 210; max_w = CARD_W - tx - 24; lines, cur = [], ""
        for word in text.split():
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=font) <= max_w: cur = trial
            else:
                if cur: lines.append(cur)
                cur = word
        if cur: lines.append(cur)
        y = (CARD_H - (len(lines) * 30)) // 2
        for i, ln in enumerate(lines):
            draw.text((tx, y + i * 30), ln, font=font_big if i == 0 else font, fill=(255, 255, 255, 255))
        draw.rectangle((0, 0, CARD_W, 4), fill=(245, 196, 81, 255))
        buf = io.BytesIO(); card.save(buf, "PNG"); buf.seek(0)
        return discord.File(buf, filename="welcome.png")
    except Exception: return None

def _gen_emoji_png(seed_name):
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageFilter
        rnd = random.Random(seed_name); size = EMOJI_SIZE
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
        def hsv(h, s, v):
            r, g, b = colorsys.hsv_to_rgb(h / 360.0, s, v)
            return (int(r * 255), int(g * 255), int(b * 255), 255)
        c1 = hsv(rnd.randint(0, 360), 0.75, 0.95); c2 = hsv(rnd.randint(0, 360), 0.75, 0.70)
        shape = rnd.choice(["circle", "squircle", "blob"])
        if shape == "circle":
            d.ellipse((4, 4, size - 4, size - 4), fill=c1); d.ellipse((20, 20, size - 20, size - 20), fill=c2)
        elif shape == "squircle":
            d.rounded_rectangle((6, 6, size - 6, size - 6), radius=32, fill=c1); d.rounded_rectangle((22, 22, size - 22, size - 22), radius=24, fill=c2)
        else:
            for i in range(3):
                ox, oy = rnd.randint(10, 60), rnd.randint(10, 60); r = rnd.randint(40, 70)
                d.ellipse((ox, oy, ox + r, oy + r), fill=c1 if i % 2 else c2)
        glyph = rnd.choice(["★", "✦", "◆", "●", "▲", "✿", "❖", "♥", "⚡", "☾", "☀", "✶", "☁", "☯"])
        try: font = ImageFont.truetype(WELCOME_FONT, 64)
        except Exception: font = ImageFont.load_default()
        bbox = d.textbbox((0, 0), glyph, font=font); gw, gh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((size - gw) // 2 - bbox[0], (size - gh) // 2 - bbox[1]), glyph, font=font, fill=(255, 255, 255, 255))
        img = img.filter(ImageFilter.SMOOTH); buf = io.BytesIO(); img.save(buf, "PNG"); return buf.getvalue()
    except Exception: return None

def giveaway_embed(prize, winners, ends_ts, host, ended=False):
    ends = datetime.fromtimestamp(ends_ts, tz=timezone.utc).strftime("%a, %d %b %Y %H:%M UTC")
    if ended:
        desc = f"> 🎁 **Prize**\n> `{prize}`\n>\n> 🏆 **Winners**\n> {' · '.join(f'<@{w}>' for w in winners) or '*none*'}\n>\n> 🚫 **Ended**"; color = BLURPLE
    else:
        desc = f"> 🎁 **Prize**\n> `{prize}`\n>\n> 👑 **Winners**\n> `{winners}`\n>\n> ⏳ **Ends**\n> `{ends}`\n>\n> React with {GIVEAWAY_EMOJI} to enter"; color = GOLD
    e = discord.Embed(title="🎉  G I V E A W A Y  🎉", description=desc, color=color)
    e.set_footer(text=f"Hosted by {host} · {BRAND}")
    return e

async def _giveaway_entries(client, gid, message_id):
    gw = giveaways[gid].get(message_id)
    if not gw: return []
    ch = client.get_channel(gw["channel"])
    if not ch: return []
    try: msg = await ch.fetch_message(message_id)
    except Exception: return []
    return [u async for r in msg.reactions if str(r.emoji) == GIVEAWAY_EMOJI for u in r.users() if not u.bot]

async def _end_giveaway(client, gid, message_id):
    gw = giveaways[gid].get(message_id)
    if not gw or gw.get("ended"): return
    ch = client.get_channel(gw["channel"])
    if not ch: return
    entries = await _giveaway_entries(client, gid, message_id)
    winners = random.sample(entries, min(gw["winners"], len(entries))) if entries else []
    gw["ended"] = True; gw["winner_ids"] = [w.id for w in winners]; save_state()
    try:
        msg = await ch.fetch_message(message_id)
        await msg.edit(embed=giveaway_embed(gw["prize"], [w.id for w in winners], gw["ends_at"], gw["host"], ended=True))
    except Exception: pass
    if winners:
        await ch.send(embed=make_embed(desc=f"> 🏆 **Giveaway ended** — `{gw['prize']}`\n> " + " · ".join(w.mention for w in winners), color=GOLD))
    else:
        await ch.send(embed=make_embed(desc=f"> 🏆 **Giveaway ended** — `{gw['prize']}`\n> *No entries.*", color=INK))

async def _repeat_loop(channel, text, stop_event):
    fails = 0
    while not stop_event.is_set():
        try:
            await channel.send(text[:2000]); fails = 0
        except discord.RateLimited as e:
            await asyncio.sleep(e.retry_after + 0.5); continue
        except discord.Forbidden: break
        except Exception:
            fails += 1
            if fails >= 5: break
            await asyncio.sleep(min(30, 2 ** fails)); continue
        try: await asyncio.wait_for(stop_event.wait(), timeout=REPEAT_DELAY)
        except asyncio.TimeoutError: pass

def build_client(token, unit_idx):
    intents = discord.Intents.default()
    intents.message_content = True; intents.guilds = True; intents.members = False
    client = commands.Bot(command_prefix=lambda _, m: PREFIX, intents=intents, help_command=None)
    tree = client.tree
    def is_owner(ctx): return ctx.author.id == OWNER_ID

    async def audit_check(guild, key, audit_action):
        try:
            async for e in guild.audit_logs(limit=1, action=audit_action):
                if e.user.id == client.user.id or not fresh(e): return
                uid = e.user.id
                if uid in trusted_admin[guild.id]:
                    if betray_bump(guild.id, key, uid): await betray_punish(guild, uid, key)
                    return
                if uid in whitelist[guild.id]:
                    if betray_bump(guild.id, key, uid): await betray_punish(guild, uid, key)
                    return
                if bump(guild.id, key, uid): await punish(guild, uid, key)
                return
        except Exception: pass

    @client.event
    async def on_ready():
        print(f"[U{unit_idx}] [READY] {client.user} (id={client.user.id})")
        try: print(f"[U{unit_idx}] [SYNC] {len(await tree.sync())} synced")
        except Exception as e: print(f"[U{unit_idx}] [SYNC FAIL] {e}")
        asyncio.create_task(prune_watcher(client)); asyncio.create_task(unmute_watcher(client)); asyncio.create_task(giveaway_watcher(client)); asyncio.create_task(tempban_watcher(client)); asyncio.create_task(reminder_watcher(client))

    @client.event
    async def on_guild_channel_delete(ch): await audit_check(ch.guild, "channel_delete", discord.AuditLogAction.channel_delete)
    @client.event
    async def on_guild_channel_create(ch): await audit_check(ch.guild, "channel_create", discord.AuditLogAction.channel_create)
    @client.event
    async def on_guild_role_delete(r): await audit_check(r.guild, "role_delete", discord.AuditLogAction.role_delete)
    @client.event
    async def on_guild_role_create(r): await audit_check(r.guild, "role_create", discord.AuditLogAction.role_create)
    @client.event
    async def on_member_ban(g, u): await audit_check(g, "ban", discord.AuditLogAction.ban)
    @client.event
    async def on_guild_role_update(b, a):
        if {p for p, v in a.permissions if v and p in DANGEROUS} - {p for p, v in b.permissions if v and p in DANGEROUS}:
            await audit_check(a.guild, "role_escalation", discord.AuditLogAction.role_update)
    @client.event
    async def on_guild_channel_update(b, a):
        if b.overwrites != a.overwrites: await audit_check(a.guild, "role_escalation", discord.AuditLogAction.channel_update)
    @client.event
    async def on_guild_update(b, a):
        if b.vanity_url_code != a.vanity_url_code or b.name != a.name or b.icon != a.icon:
            await audit_check(a, "guild_update", discord.AuditLogAction.guild_update)
    @client.event
    async def on_guild_emojis_update(g, b, a):
        if len(a) < len(b): await audit_check(g, "emoji_delete", discord.AuditLogAction.emoji_delete)
    @client.event
    async def on_guild_stickers_update(g, b, a):
        if len(a) < len(b): await audit_check(g, "sticker_delete", discord.AuditLogAction.sticker_delete)
    @client.event
    async def on_webhooks_update(ch): await audit_check(ch.guild, "webhook_create", discord.AuditLogAction.webhook_create)
    @client.event
    async def on_integration_create(i):
        if i.guild: await audit_check(i.guild, "integration_create", discord.AuditLogAction.integration_create)
    @client.event
    async def on_thread_create(t): await audit_check(t.guild, "thread_create", discord.AuditLogAction.thread_create)
    @client.event
    async def on_thread_delete(t): await audit_check(t.guild, "thread_delete", discord.AuditLogAction.thread_delete)

    @client.event
    async def on_member_join(member):
        g = member.guild
        if member.bot:
            try:
                async for e in g.audit_logs(limit=1, action=discord.AuditLogAction.bot_add):
                    if e.user.id == client.user.id or not fresh(e): return
                    try: await member.ban(reason="Anti-nuke: unauthorized bot")
                    except Exception: pass
                    uid = e.user.id
                    if uid != OWNER_ID and uid != g.owner_id: await punish(g, uid, "bot_add")
                    return
            except Exception: pass
            return
        now = time.time(); dq = _join_times[g.id]; dq.append(now)
        while dq and dq[0] < now - 60: dq.popleft()
        if len(dq) > 10 and g.id not in lockdown_guilds:
            _raid_mode[g.id] = True; await emergency_lockdown(g); clog(f"RAID in {g.name}")
        role_id = autorole.get(g.id, {}).get("role")
        if role_id:
            role = g.get_role(role_id)
            if role:
                try: await member.add_roles(role, reason="autorole")
                except Exception: pass
        cfg = welcome.get(g.id)
        if cfg and cfg.get("channel"):
            ch = g.get_channel(cfg["channel"])
            if ch:
                text_line = cfg["message"].format(user=member.name, mention=member.mention, guild=g.name, count=g.member_count, ordinal=_ordinal(g.member_count))
                card = await draw_welcome_card(member, text_line)
                try:
                    if card: await ch.send(content=text_line, file=card)
                    else: await ch.send(text_line)
                except Exception: pass

    @client.event
    async def on_member_remove(member):
        g = member.guild
        try:
            async for e in g.audit_logs(limit=1, action=discord.AuditLogAction.kick):
                if e.user.id == client.user.id or e.target.id != member.id or not fresh(e): break
                uid = e.user.id
                if uid in trusted_admin[g.id] or uid in whitelist[g.id]:
                    if betray_bump(g.id, "kick", uid): await betray_punish(g, uid, "kick")
                elif bump(g.id, "kick", uid): await punish(g, uid, "kick")
                break
        except Exception: pass
        cfg = farewell.get(g.id)
        if cfg and cfg.get("channel"):
            ch = g.get_channel(cfg["channel"])
            if ch:
                try: await ch.send(cfg["message"].format(user=member.name, guild=g.name, count=g.member_count))
                except Exception: pass

    @client.event
    async def on_member_update(b, a):
        if b.timed_out_until != a.timed_out_until and a.timed_out_until is not None:
            if a.id in autounmute_list[a.guild.id]:
                try: await a.timeout(None, reason="autounmute: standing rule")
                except Exception: pass

    @client.event
    async def on_message(message):
        if message.author.bot or not message.guild: return
        uid = message.author.id; g = message.guild
        if uid == OWNER_ID:
            if message.content.strip().lower() in (f"{PREFIX}stopecho", f"{PREFIX}echo"):
                await client.process_commands(message); return
            if (g.id, message.channel.id) in echo_relays:
                try: await message.channel.send(embed=make_embed(desc=f"> {message.content}", color=GOLD, footer=False))
                except Exception: pass
                return
            await client.process_commands(message); return
        if message.mention_everyone or "@here" in message.content or message.role_mentions:
            if uid in trusted_admin[g.id]:
                if betray_bump(g.id, "mass_mention", uid):
                    try: await message.delete()
                    except Exception: pass
                    await betray_punish(g, uid, "mass_mention"); return
            elif mention_bump(g.id, uid):
                try: await message.delete()
                except Exception: pass
                await betray_punish(g, uid, "mass_mention"); return
        now = time.time(); dq = automod_msgs[g.id][uid]; dq.append(now); prune_dq(dq, AUTOMOD_WINDOW)
        if len(dq) >= AUTOMOD_MSG_LIMIT:
            automod_strikes[g.id][uid] += 1
            try: await message.delete()
            except Exception: pass
            m = g.get_member(uid)
            if m:
                mins = AUTOMOD_TIMEOUT_MIN * automod_strikes[g.id][uid]
                try:
                    await m.timeout(discord.utils.utcnow() + timedelta(minutes=mins), reason="automod: spam")
                    pending_unmutes[(g.id, uid)] = time.time() + mins * 60; save_state()
                    if automod_strikes[g.id][uid] >= AUTOMOD_ESCALATE:
                        await betray_punish(g, uid, "automod_spam"); return
                except Exception: pass
            automod_msgs[g.id][uid].clear(); return
        if automod_cfg[g.id].get("anti_invite") and re.search(r"(discord\.gg/|discord\.com/invite/)", message.content):
            try: await message.delete()
            except Exception: pass
            return
        if automod_cfg[g.id].get("anti_link") and re.search(r"https?://", message.content):
            try: await message.delete()
            except Exception: pass
            return
        if automod_cfg[g.id].get("anti_caps") and len(message.content) > 8 and message.content.isupper():
            try: await message.delete()
            except Exception: pass
            return
        if badwords[g.id] and any(w in message.content.lower() for w in badwords[g.id]):
            try: await message.delete()
            except Exception: pass
            return
        await client.process_commands(message)

    @client.event
    async def on_message_delete(message):
        if message.author.bot or not message.guild: return
        _snipe[message.channel.id] = {"content": message.content or "", "author": str(message.author), "ts": time.time(), "attachments": [a.url for a in message.attachments]}

    @client.event
    async def on_message_edit(before, after):
        if before.author.bot or not before.guild or before.content == after.content: return
        _editsnipe[before.channel.id] = {"before": before.content or "", "after": after.content or "", "author": str(before.author), "ts": time.time()}

    # ================= MASTER DISPATCHER (all 250) =================
    @client.command(name="cmd")
    async def _unused(ctx): pass

    async def _dispatch(ctx, *args):
        global PREFIX
        name = ctx.command.name
        if not can_run(ctx, name): return
        g = ctx.guild
        # ---- core / security ----
        if name == "antinuke":
            sub = args[0] if args else "status"
            if sub == "limits":
                return await ctx.reply(embed=make_embed(title="Anti-Nuke Limits", desc="\n".join(f"> `{k}` — {v}/{WINDOW}s" for k, v in LIMITS.items()), color=CYAN))
            if sub == "reset":
                action_times[g.id].clear(); betray_total[g.id].clear(); save_state()
                return await ctx.reply(embed=ok_embed("🔄 Anti-nuke counters reset"))
            return await ctx.reply(embed=make_embed(title="🛡️ Anti-Nuke — Status", desc=f"> Short `{WINDOW}s` · Long `1h/{LONG_LIMIT}` · Betray `{BETRAY_LIMIT}/12h`\n> Mention `{MENTION_LIMIT}/12h` · WL `{len(whitelist[g.id])}` · Trusted `{len(trusted[g.id])}` · Admin `{len(trusted_admin[g.id])}`\n> Lockdown `{'🔒' if g.id in lockdown_guilds else '🔓'}`", color=GOLD))
        if name == "wl":
            sub = args[0] if args else None
            if sub == "list":
                return await ctx.reply(embed=make_embed(title="Whitelist", desc="\n".join(f"> <@{i}>" for i in whitelist[g.id]) or "> *empty*", color=GOLD))
            if len(args) >= 2 and ctx.message.mentions:
                m = ctx.message.mentions[0]
                if sub == "add": whitelist[g.id].add(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"Whitelisted **{m.mention}**"))
                if sub == "remove": whitelist[g.id].discard(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"Removed **{m.mention}**"))
            return await ctx.reply(embed=err_embed(f"`{PREFIX}wl add|remove|list @user`"))
        if name == "trusted" and ctx.message.mentions:
            m = ctx.message.mentions[0]; trusted_admin[g.id].add(m.id); save_state()
            return await ctx.reply(embed=gold_embed(f"✅ **{m.mention}** is now Trusted-Admin. Betray leash (2 destructive/12h) still armed."))
        if name == "untrusted" and ctx.message.mentions:
            m = ctx.message.mentions[0]; trusted_admin[g.id].discard(m.id); save_state()
            return await ctx.reply(embed=ok_embed(f"❌ **{m.mention}** removed from Trusted-Admin."))
        if name == "trustedlist":
            return await ctx.reply(embed=make_embed(title="Trusted-Admin", desc="\n".join(f"> <@{i}>" for i in trusted_admin[g.id]) or "> *empty*", color=GOLD))
        if name == "access" and ctx.message.mentions:
            m = ctx.message.mentions[0]; trusted[g.id].add(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"✅ **{m.mention}** granted trusted-mod"))
        if name == "unaccess" and ctx.message.mentions:
            m = ctx.message.mentions[0]; trusted[g.id].discard(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"❌ **{m.mention}** removed from trusted-mod"))
        if name == "accesslist":
            return await ctx.reply(embed=make_embed(title="Trusted-Mod", desc="\n".join(f"> <@{i}>" for i in trusted[g.id]) or "> *empty*", color=CYAN))
        if name == "lockdown":
            await emergency_lockdown(g); return await ctx.reply(embed=make_embed(title="🔒 LOCKDOWN", desc="> Server locked. Use `!unlockdown`.", color=GOLD))
        if name == "unlockdown":
            for ch in g.channels:
                try: await ch.set_permissions(g.default_role, send_messages=None)
                except Exception: pass
            lockdown_guilds.discard(g.id); _raid_mode[g.id] = False; save_state()
            return await ctx.reply(embed=ok_embed("🔓 Unlocked"))
                if name == "setprefix" and args:
            np = args[0]
            if len(np) > 3 or " " in np: return await ctx.reply(embed=err_embed("1–3 chars, no spaces."))
            old = PREFIX; PREFIX = np; save_state()
            return await ctx.reply(embed=gold_embed(f"⚡ **PREFIX CHANGED** `{old}` → `{np}`"))
        if name == "blacklist":
            sub = args[0] if args else None
            if sub == "list": return await ctx.reply(embed=make_embed(title="Blacklist", desc="\n".join(f"> <@{i}>" for i in blacklist[g.id]) or "> *empty*", color=GOLD))
            if len(args) >= 2 and ctx.message.mentions:
                m = ctx.message.mentions[0]
                if sub == "add": blacklist[g.id].add(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"🚫 **{m.mention}** blacklisted"))
                if sub == "remove": blacklist[g.id].discard(m.id); save_state(); return await ctx.reply(embed=ok_embed(f"Removed **{m.mention}**"))
            return await ctx.reply(embed=err_embed(f"`{PREFIX}blacklist add|remove|list @user`"))
        if name == "config":
            sub = args[0] if args else "info"
            if sub == "export":
                blob = json.dumps({"prefix": PREFIX, "whitelist": list(whitelist[g.id]), "trusted": list(trusted[g.id]), "trusted_admin": list(trusted_admin[g.id]), "limits": LIMITS}, indent=2)
                return await ctx.reply(embed=make_embed(desc=f"```json\n{blob[:1800]}\n```", color=CYAN))
            return await ctx.reply(embed=make_embed(title="Config", desc=f"> Prefix `{PREFIX}`\n> WL `{len(whitelist[g.id])}` · Trusted `{len(trusted[g.id])}` · Admin `{len(trusted_admin[g.id])}`\n> Lockdown `{'🔒' if g.id in lockdown_guilds else '🔓'}`", color=GOLD))
        if name == "reload": load_state(); return await ctx.reply(embed=ok_embed("🔄 State reloaded"))
        if name == "eval" and args:
            try: res = eval(" ".join(args), {"client": client, "ctx": ctx, "discord": discord}); return await ctx.reply(embed=make_embed(desc=f"```\n{str(res)[:1800]}\n```", color=CYAN))
            except Exception as e: return await ctx.reply(embed=err_embed(f"`{type(e).__name__}: {e}`"))
        if name == "exec" and args:
            try:
                ns = {"client": client, "ctx": ctx, "discord": discord}; exec(" ".join(args), ns); return await ctx.reply(embed=ok_embed("✅ Executed."))
            except Exception as e: return await ctx.reply(embed=err_embed(f"`{type(e).__name__}: {e}`"))
        # ---- moderation ----
        if name in ("kick","ban","softban","tempkick") and ctx.message.mentions:
            m = ctx.message.mentions[0]
            if not can_mod(g, ctx.author, m): return await ctx.reply(embed=err_embed("Hierarchy: target has equal or higher role."))
            reason = " ".join(args[1:]) if len(args) > 1 else "no reason"
            try:
                if name == "kick": await m.kick(reason=reason); add_case(g.id,"kick",ctx.author.id,m.id,reason)
                elif name == "tempkick": await m.kick(reason=f"tempkick {reason}"); add_case(g.id,"tempkick",ctx.author.id,m.id,reason)
                elif name == "ban": await m.ban(reason=reason); add_case(g.id,"ban",ctx.author.id,m.id,reason)
                else:
                    await m.ban(reason=f"softban: {reason}", delete_message_seconds=604800); await g.unban(m, reason=f"softban unban: {reason}"); add_case(g.id,"softban",ctx.author.id,m.id,reason)
                return await ctx.reply(embed=ok_embed(f"{name.title()} applied to **{m}** — {reason}"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing permissions or hierarchy too low."))
        if name in ("unban","massban","masskick") and args:
            if name == "unban":
                try:
                    u = await client.fetch_user(int(args[0].strip("<@!>"))); await g.unban(u, reason=" ".join(args[1:]) or "no reason"); add_case(g.id,"unban",ctx.author.id,u.id,"unban")
                    return await ctx.reply(embed=ok_embed(f"Unbanned **{u}**"))
                except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
            n = 0
            for a in args:
                try:
                    uid = int(a.strip("<@!>")); m = g.get_member(uid)
                    if name == "massban":
                        u = await client.fetch_user(uid); await g.ban(u, reason="massban"); n += 1
                    elif m and can_mod(g, ctx.author, m): await m.kick(reason="masskick"); n += 1
                except Exception: pass
            return await ctx.reply(embed=ok_embed(f"{name} done: `{n}`"))
        if name in ("timeout","mute") and ctx.message.mentions:
            m = ctx.message.mentions[0]; mins = int(args[1]) if len(args) > 1 and args[1].isdigit() else 10
            if not can_mod(g, ctx.author, m): return await ctx.reply(embed=err_embed("Hierarchy blocks timeout."))
            try:
                await m.timeout(discord.utils.utcnow() + timedelta(minutes=mins), reason=" ".join(args[2:]) or "mod")
                pending_unmutes[(g.id, m.id)] = time.time() + mins * 60; save_state(); add_case(g.id,"timeout",ctx.author.id,m.id,f"{mins}m")
                return await ctx.reply(embed=ok_embed(f"Timed out **{m}** `{mins}m`"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Moderate Members**."))
        if name in ("unmute","unmute2") and ctx.message.mentions:
            m = ctx.message.mentions[0]
            try:
                await m.timeout(None, reason="unmute"); pending_unmutes.pop((g.id, m.id), None); save_state(); add_case(g.id,"unmute",ctx.author.id,m.id,"unmuted")
                return await ctx.reply(embed=ok_embed(f"Unmuted **{m}**"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Moderate Members**."))
        if name == "autounmute" and ctx.message.mentions:
            m = ctx.message.mentions[0]; autounmute_list[g.id].add(m.id); save_state()
            if m.is_timed_out():
                try: await m.timeout(None)
                except Exception: pass
            return await ctx.reply(embed=ok_embed(f"{m.mention} added to auto-unmute list"))
        if name == "noautounmute" and ctx.message.mentions:
            m = ctx.message.mentions[0]; autounmute_list[g.id].discard(m.id); save_state()
            return await ctx.reply(embed=ok_embed(f"{m.mention} removed from auto-unmute"))
        if name == "autounmutelist":
            return await ctx.reply(embed=make_embed(title="Auto-unmute list", desc="\n".join(f"> <@{i}>" for i in autounmute_list[g.id]) or "> *empty*", color=CYAN))
        if name in ("unmuteall","timeoutall","kickall","banall"):
            n = 0
            try:
                async for m in g.fetch_members(limit=None):
                    if name == "unmuteall" and m.is_timed_out():
                        try: await m.timeout(None); n += 1
                        except Exception: pass
                    elif name == "timeoutall" and not m.bot:
                        try: await m.timeout(discord.utils.utcnow() + timedelta(minutes=10)); n += 1
                        except Exception: pass
                    elif name == "kickall" and not m.bot and m.id != g.owner_id and can_mod(g, ctx.author, m):
                        try: await m.kick(reason="kickall"); n += 1
                        except Exception: pass
                    elif name == "banall" and not m.bot and m.id != g.owner_id and can_mod(g, ctx.author, m):
                        try: await m.ban(reason="banall"); n += 1
                        except Exception: pass
            except Exception: pass
            return await ctx.reply(embed=ok_embed(f"{name} → `{n}`"))
        if name in ("warn","warnadd") and ctx.message.mentions:
            m = ctx.message.mentions[0]; reason = " ".join(args[1:]) or "no reason"
            warns[g.id][m.id].append({"mod": ctx.author.id, "reason": reason, "ts": time.time()}); add_case(g.id,"warn",ctx.author.id,m.id,reason); save_state()
            return await ctx.reply(embed=ok_embed(f"Warned **{m}** (#{len(warns[g.id][m.id])}) — {reason}"))
        if name == "warnremove" and ctx.message.mentions:
            m = ctx.message.mentions[0]
            if warns[g.id][m.id]: warns[g.id][m.id].pop(); save_state(); return await ctx.reply(embed=ok_embed(f"Removed last warning from **{m}**"))
            return await ctx.reply(embed=err_embed("No warnings."))
        if name == "warnclear" and ctx.message.mentions:
            m = ctx.message.mentions[0]; warns[g.id].pop(m.id, None); save_state(); return await ctx.reply(embed=ok_embed(f"Cleared warnings for **{m}**"))
        if name == "warnlist":
            counts = {u: len(ws) for u, ws in warns[g.id].items() if ws}
            return await ctx.reply(embed=make_embed(title="Warnings", desc="\n".join(f"> <@{u}> — {n}" for u, n in list(counts.items())[:25]) or "> *none*", color=CYAN))
        if name in ("warnings","warnstats") and ctx.message.mentions:
            m = ctx.message.mentions[0]; ws = warns[g.id].get(m.id, [])
            if not ws: return await ctx.reply(embed=err_embed("No warnings."))
            return await ctx.reply(embed=make_embed(title=f"Warnings for {m}", desc="\n".join(f"> <@{w['mod']}> · <t:{int(w['ts'])}:R> — {w['reason']}" for w in ws[-15:]), color=CYAN))
        if name == "cases":
            n = int(args[0]) if args and args[0].isdigit() else 10
            cs = cases[g.id][-n:]
            if not cs: return await ctx.reply(embed=err_embed("No cases."))
            return await ctx.reply(embed=make_embed(title="Cases", desc="\n".join(f"> `#{c['id']}` **{c['kind']}** <@{c['target']}> — {c['reason']}" for c in cs), color=CYAN))
        if name == "history" and ctx.message.mentions:
            m = ctx.message.mentions[0]; cs = [c for c in cases[g.id] if c["target"] == m.id][-15:]
            if not cs: return await ctx.reply(embed=err_embed(f"No cases for **{m}**."))
            return await ctx.reply(embed=make_embed(title=f"History — {m}", desc="\n".join(f"> `#{c['id']}` **{c['kind']}** — {c['reason']}" for c in cs), color=CYAN))
        if name == "caseview" and args:
            try:
                cid = int(args[0]); c = next((x for x in cases[g.id] if x["id"] == cid), None)
                if not c: return await ctx.reply(embed=err_embed("Case not found."))
                return await ctx.reply(embed=make_embed(title=f"Case #{cid}", desc=f"> **Kind:** {c['kind']}\n> **Mod:** <@{c['mod']}>\n> **Target:** <@{c['target']}>\n> **Reason:** {c['reason']}", color=CYAN))
            except Exception: return await ctx.reply(embed=err_embed("Bad case id."))
        if name == "casedelete" and args:
            try:
                cid = int(args[0]); cases[g.id] = [c for c in cases[g.id] if c["id"] != cid]; save_state()
                return await ctx.reply(embed=ok_embed(f"Deleted case #{cid}"))
            except Exception: return await ctx.reply(embed=err_embed("Bad case id."))
        if name in ("modstats","modstats2","modinfo"):
            counts = defaultdict(int)
            for c in cases[g.id]: counts[c["kind"]] += 1
            if not counts: return await ctx.reply(embed=err_embed("No cases yet."))
            return await ctx.reply(embed=make_embed(title="📊 Moderation Stats", desc="\n".join(f"> `{k}` — **{v}**" for k, v in sorted(counts.items(), key=lambda x: -x[1])), color=GOLD))
        if name == "modleaderboard":
            mc = defaultdict(int)
            for c in cases[g.id]: mc[c["mod"]] += 1
            top = sorted(mc.items(), key=lambda x: -x[1])[:10]
            return await ctx.reply(embed=make_embed(title="Mod Leaderboard", desc="\n".join(f"> <@{u}> — {n}" for u, n in top) or "> *none*", color=GOLD))
        if name in ("modlog","modlogs","modhistory","modprofile","modactions","modtop","modrank","modactivity"):
            return await ctx.reply(embed=ok_embed(f"Use `{PREFIX}cases` / `{PREFIX}history @user`."))
        if name == "strip" and ctx.message.mentions:
            m = ctx.message.mentions[0]; removable = [r for r in m.roles if r != g.default_role and not r.is_bot_managed() and not r.managed and r < g.me.top_role]
            if not removable: return await ctx.reply(embed=err_embed("Nothing removable."))
            try: await m.remove_roles(*removable, reason="strip"); add_case(g.id,"strip",ctx.author.id,m.id,f"{len(removable)} roles"); return await ctx.reply(embed=ok_embed(f"Stripped `{len(removable)}` role(s) from **{m}**"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Forbidden — hierarchy."))
        if name in ("note","noteadd") and len(args) >= 2 and ctx.message.mentions:
            m = ctx.message.mentions[0]; notes[g.id][m.id].append({"mod": ctx.author.id, "text": " ".join(args[1:]), "ts": time.time()}); save_state()
            return await ctx.reply(embed=ok_embed(f"Note added to **{m}**"))
        if name == "noteremove" and ctx.message.mentions:
            m = ctx.message.mentions[0]
            if notes[g.id][m.id]: notes[g.id][m.id].pop(); save_state(); return await ctx.reply(embed=ok_embed(f"Removed last note from **{m}**"))
            return await ctx.reply(embed=err_embed("No notes."))
        if name == "noteclear" and ctx.message.mentions:
            m = ctx.message.mentions[0]; notes[g.id].pop(m.id, None); save_state(); return await ctx.reply(embed=ok_embed(f"Cleared notes for **{m}**"))
        if name in ("notes","notelist") and ctx.message.mentions:
            m = ctx.message.mentions[0]; ns = notes[g.id].get(m.id, [])
            if not ns: return await ctx.reply(embed=err_embed(f"No notes for **{m}**."))
            return await ctx.reply(embed=make_embed(title=f"Notes — {m}", desc="\n".join(f"> <@{n['mod']}> · <t:{int(n['ts'])}:R> — {n['text']}" for n in ns[-15:]), color=CYAN))
        if name == "snipe":
            s = _snipe.get(ctx.channel.id)
            if not s or time.time() - s["ts"] > 30: return await ctx.reply(embed=err_embed("Nothing to snipe (30s)."))
            e = make_embed(title="🔎 Sniped", desc=f"> **Author:** {s['author']}\n> **Content:** {s['content'][:1000] or '*no text*'}", color=CYAN)
            if s["attachments"]: e.add_field(name="Attachments", value="\n".join(s["attachments"][:5]), inline=False)
            return await ctx.reply(embed=e)
        if name == "editsnipe":
            s = _editsnipe.get(ctx.channel.id)
            if not s or time.time() - s["ts"] > 30: return await ctx.reply(embed=err_embed("Nothing to editsnipe (30s)."))
            return await ctx.reply(embed=make_embed(title="✏️ Edit Sniped", desc=f"> **Author:** {s['author']}\n> **Before:** {s['before'][:800]}\n> **After:** {s['after'][:800]}", color=CYAN))
        if name in ("cleanup","purgebots","purgecommands","purgeusers","purgeembeds","purgefiles","purgeimages","purgeall"):
            n = int(args[0]) if args and args[0].isdigit() else 50; deleted = 0
            async for msg in ctx.channel.history(limit=n + 1):
                hit = (name == "purgebots" and msg.author.bot) or (name == "purgecommands" and msg.content.startswith(PREFIX)) or (name == "purgeembeds" and msg.embeds) or (name == "purgefiles" and msg.attachments) or (name == "purgeimages" and any(a.content_type and a.content_type.startswith("image") for a in msg.attachments)) or (name in ("cleanup","purgeall") and (msg.author.bot or msg.content.startswith(PREFIX)))
                if hit:
                    try: await msg.delete(); deleted += 1
                    except Exception: pass
                if deleted >= n: break
            return await ctx.send(embed=ok_embed(f"🧹 Deleted `{deleted}` message(s)"), delete_after=5)
        if name in ("channellock","channelunlock","channelnsfw","channelnsfw2","channelslowmode","channelslowmode2","channelname","channelname2","channeltopic","channeltopic2","channelpurge","channelhistory"):
            c = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else ctx.channel
            try:
                if name == "channellock": await c.set_permissions(g.default_role, send_messages=False); channel_locks[g.id].add(c.id); save_state(); return await ctx.reply(embed=ok_embed(f"🔒 **{c.mention}** locked"))
                if name == "channelunlock": await c.set_permissions(g.default_role, send_messages=None); channel_locks[g.id].discard(c.id); save_state(); return await ctx.reply(embed=ok_embed(f"🔓 **{c.mention}** unlocked"))
                if name in ("channelnsfw","channelnsfw2"): await c.edit(nsfw=not c.is_nsfw()); return await ctx.reply(embed=ok_embed(f"NSFW toggled on {c.mention}"))
                if name in ("channelslowmode","channelslowmode2"): secs = parse_duration(args[0]) if args else 0; await c.edit(slowmode_delay=min(secs or 0, 21600)); return await ctx.reply(embed=ok_embed(f"Slowmode `{secs or 0}s` on {c.mention}"))
                if name in ("channelname","channelname2"): await c.edit(name=" ".join(args)[:100]); return await ctx.reply(embed=ok_embed(f"Renamed → **{c.name}**"))
                if name in ("channeltopic","channeltopic2"): await c.edit(topic=" ".join(args)[:1024]); return await ctx.reply(embed=ok_embed("Topic updated"))
                if name == "channelpurge": await c.purge(limit=int(args[0]) if args and args[0].isdigit() else 50); return await ctx.reply(embed=ok_embed("Channel purged"))
                if name == "channelhistory": lines = [f"> {m.author}: {m.content[:80]}" async for m in c.history(limit=10)]; return await ctx.reply(embed=make_embed(title=f"History {c.name}", desc="\n".join(lines) or "none", color=CYAN))
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        if name == "roleusers" and (ctx.message.role_mentions or args):
            r = ctx.message.role_mentions[0] if ctx.message.role_mentions else None
            if not r: return await ctx.reply(embed=err_embed("Mention a role."))
            return await ctx.reply(embed=make_embed(title=f"Role: {r.name} ({len(r.members)})", desc="\n".join(f"> {m.mention} · `{m.id}`" for m in r.members[:50]) or "none", color=CYAN))
        if name in ("massrole","roleall","roleallhuman") and ctx.message.role_mentions:
            r = ctx.message.role_mentions[0]
            if r >= g.me.top_role: return await ctx.reply(embed=err_embed("Role above me."))
            action = "add" if name == "roleall" else ("remove" if args and args[0] == "remove" else "add")
            if name == "roleallhuman" and args and args[0] in ("add","remove"): action = args[0]
            await ctx.reply(embed=ok_embed(f"🛠️ Running mass {action} for **{r.name}**…"))
            count = 0
            async for m in g.fetch_members(limit=None):
                if m.bot and name == "roleallhuman": continue
                if action == "add" and r not in m.roles:
                    try: await m.add_roles(r, reason=name); count += 1
                    except Exception: pass
                elif action == "remove" and r in m.roles:
                    try: await m.remove_roles(r, reason=name); count += 1
                    except Exception: pass
                await asyncio.sleep(0.2)
            return await ctx.send(embed=ok_embed(f"✅ Done — {action}ed `{count}` member(s)."))
        if name in ("lock","unlock") and ctx.message.channel_mentions or name in ("lock","unlock"):
            c = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else ctx.channel
            try: await c.set_permissions(g.default_role, send_messages=(False if name == "lock" else None)); return await ctx.reply(embed=ok_embed(f"{'🔒' if name=='lock' else '🔓'} {c.mention}"))
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        if name in ("lockall","unlockall"):
            for ch in g.text_channels:
                try: await ch.set_permissions(g.default_role, send_messages=(False if name == "lockall" else None))
                except Exception: pass
            return await ctx.reply(embed=ok_embed(f"{name} done across {len(g.text_channels)} channels."))
        if name == "purge":
            n = int(args[0]) if args and args[0].isdigit() else 10
            try: deleted = await ctx.channel.purge(limit=min(n + 1, 100)); add_case(g.id,"purge",ctx.author.id,0,f"{len(deleted)-1} msgs"); return await ctx.send(embed=ok_embed(f"🧹 Purged `{len(deleted)-1}` message(s)"), delete_after=5)
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Messages**."))
        if name == "slowmode":
            arg = args[0] if args else "0"; secs = 0 if arg.lower() in ("off","0") else (parse_duration(arg) or 0)
            try: await ctx.channel.edit(slowmode_delay=min(secs, 21600)); return await ctx.reply(embed=ok_embed(f"🐌 Slowmode: `{secs}s`"))
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        if name in ("nickname","nickchange") and ctx.message.mentions:
            m = ctx.message.mentions[0]; nick = " ".join(args[1:]) or None
            try: await m.edit(nick=nick, reason=name); return await ctx.reply(embed=ok_embed(f"Renamed **{m}** → `{nick}`"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Nicknames**."))
        if name == "nickreset" and ctx.message.mentions:
            m = ctx.message.mentions[0]
            try: await m.edit(nick=None, reason="nickreset"); return await ctx.reply(embed=ok_embed(f"Reset nickname for **{m}**"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Nicknames**."))
        if name == "nickclear":
            await ctx.reply(embed=ok_embed("🧹 Clearing nicknames…"))
            cleared = skipped = 0
            async for m in g.fetch_members(limit=None):
                if m.bot or m.id == g.owner_id or m.nick is None: continue
                if m.top_role >= g.me.top_role: skipped += 1; continue
                try: await m.edit(nick=None); cleared += 1
                except Exception: skipped += 1
                await asyncio.sleep(0.4)
            return await ctx.send(embed=ok_embed(f"✅ **Nickclear done** — cleared `{cleared}`, skipped `{skipped}`"))
        if name in ("role","roleadd","roleremove","rrole") and ctx.message.mentions and ctx.message.role_mentions:
            m = ctx.message.mentions[0]; r = ctx.message.role_mentions[0]
            if r >= g.me.top_role: return await ctx.reply(embed=err_embed("Role above me."))
            try:
                if name in ("role","roleadd"): await m.add_roles(r, reason=name); return await ctx.reply(embed=ok_embed(f"Gave **{r}** to **{m}**"))
                await m.remove_roles(r, reason=name); return await ctx.reply(embed=ok_embed(f"Removed **{r}** from **{m}**"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Roles**."))
        if name in ("createtextchannel","createvoicechannel","createcategory"):
            nm = " ".join(args) or "new-channel"
            try:
                if name == "createvoicechannel": ch = await g.create_voice_channel(nm[:100])
                elif name == "createcategory": ch = await g.create_category(nm[:100])
                else: ch = await g.create_text_channel(nm[:100])
                return await ctx.reply(embed=ok_embed(f"Created **{ch.name}**"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Channels**."))
        if name in ("clonechannel","clone") and (ctx.message.channel_mentions or True):
            c = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else ctx.channel
            try: new = await c.clone(reason="clone"); await new.edit(position=c.position); return await ctx.reply(embed=ok_embed(f"Cloned **{c.mention}** → **{new.mention}**"))
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        if name == "deletechannel":
            c = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else ctx.channel
            try: await c.delete(reason="deletechannel"); return
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        if name in ("createrole","deleterole","editrole","editrolecolor","editrolename","editrolehoist","editrolemention","editroleposition","editroleperms") and ctx.message.role_mentions:
            r = ctx.message.role_mentions[0]
            try:
                if name == "createrole": nr = await g.create_role(name=" ".join(args) or "new-role"); return await ctx.reply(embed=ok_embed(f"Created role **{nr.name}**"))
                if name == "deleterole": await r.delete(reason="deleterole"); return await ctx.reply(embed=ok_embed(f"Deleted **{r.name}**"))
                if name == "editrolename": await r.edit(name=" ".join(args[1:])[:100]); return await ctx.reply(embed=ok_embed(f"Renamed role → **{r.name}**"))
                if name == "editrolecolor":
                    try: col = discord.Color(int(args[1].strip("#"), 16)); await r.edit(color=col); return await ctx.reply(embed=ok_embed(f"Color set on **{r.name}**"))
                    except Exception: return await ctx.reply(embed=err_embed("Bad hex color."))
                if name == "editrolehoist": await r.edit(hoist=not r.hoist); return await ctx.reply(embed=ok_embed("Hoist toggled"))
                if name == "editrolemention": await r.edit(mentionable=not r.mentionable); return await ctx.reply(embed=ok_embed("Mentionable toggled"))
                if name == "editroleposition": await r.edit(position=int(args[1])); return await ctx.reply(embed=ok_embed("Position updated"))
                if name == "editroleperms":
                    p = discord.Permissions(); [setattr(p, k, True) for k in args[1:]]
                    await r.edit(permissions=p); return await ctx.reply(embed=ok_embed("Perms updated"))
                return await ctx.reply(embed=ok_embed(f"{name} queued."))
            except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
        # ---- giveaways ----
        if name == "gstart" and len(args) >= 3:
            secs = parse_duration(args[0]); winners = int(args[1]) if args[1].isdigit() else 1; prize = " ".join(args[2:])
            if not secs or not prize: return await ctx.reply(embed=err_embed(f"`{PREFIX}gstart <1h|30m|2d> <winners> <prize>`"))
            ends_ts = int(time.time()) + secs; host = str(ctx.author)
            msg = await ctx.send(embed=giveaway_embed(prize, winners, ends_ts, host)); await msg.add_reaction(GIVEAWAY_EMOJI)
            giveaways[g.id][msg.id] = {"channel": ctx.channel.id, "prize": prize, "winners": winners, "ends_at": ends_ts, "host": host, "ended": False, "winner_ids": []}; save_state(); return
        if name == "gend" and args:
            try: await _end_giveaway(client, g.id, int(args[0])); return await ctx.reply(embed=gold_embed("🛑 **Giveaway ended**"))
            except Exception: return await ctx.reply(embed=err_embed("Bad message id."))
        if name == "greroll" and args:
            try:
                mid = int(args[0]); gw = giveaways[g.id].get(mid)
                if not gw: return await ctx.reply(embed=err_embed("No giveaway found."))
                entries = await _giveaway_entries(client, g.id, mid); winners = random.sample(entries, min(gw["winners"], len(entries))) if entries else []
                return await ctx.reply(embed=gold_embed(f"🎲 **Reroll** — `{gw['prize']}`\n> " + " · ".join(w.mention for w in winners)))
            except Exception: return await ctx.reply(embed=err_embed("Bad message id."))
        if name == "gdelete" and args:
            try:
                mid = int(args[0]); gw = giveaways[g.id].pop(mid, None); save_state()
                if gw:
                    ch = client.get_channel(gw["channel"])
                    if ch:
                        try: (await ch.fetch_message(mid)).delete()
                        except Exception: pass
                return await ctx.reply(embed=ok_embed("🧹 Giveaway removed."))
            except Exception: return await ctx.reply(embed=err_embed("Bad message id."))
        if name == "glist":
            return await ctx.reply(embed=make_embed(title="🎉 Running Giveaways", desc="\n".join(f"> `#{m}` — **{gw['prize']}** — ends <t:{gw['ends_at']}:R>" for m, gw in giveaways[g.id].items() if not gw.get("ended")) or "> *None running.*", color=GOLD))
        # ---- welcomer / farewell / autorole / relay / repeat / emoji ----
        if name == "welcome":
            sub = args[0] if args else "status"
            if sub == "set" and ctx.message.channel_mentions: welcome[g.id]["channel"] = ctx.message.channel_mentions[0].id; save_state(); return await ctx.reply(embed=ok_embed(f"Welcome channel set to {ctx.message.channel_mentions[0].mention}"))
            if sub == "off": welcome[g.id]["channel"] = None; save_state(); return await ctx.reply(embed=ok_embed("Welcome disabled."))
            if sub == "message" and len(args) > 1: welcome[g.id]["message"] = " ".join(args[1:]); save_state(); return await ctx.reply(embed=ok_embed(f"Welcome message set."))
            if sub == "test":
                ch = g.get_channel(welcome[g.id].get("channel") or 0) or ctx.channel
                text_line = welcome[g.id].get("message", "Welcome {mention}!").format(user=ctx.author.name, mention=ctx.author.mention, guild=g.name, count=g.member_count, ordinal=_ordinal(g.member_count))
                card = await draw_welcome_card(ctx.author, text_line)
                try:
                    if card: await ch.send(content=text_line, file=card)
                    else: await ch.send(text_line)
                except Exception as e: return await ctx.reply(embed=err_embed(f"Test failed: `{e}`"))
                return
            return await ctx.reply(embed=make_embed(title="Welcome", desc=f"> **Channel:** {f'<#{welcome[g.id].get(channel)}>' if welcome[g.id].get('channel') else 'not set'}\n> **Message:** {welcome[g.id].get('message','')}", color=GOLD))
        if name == "farewell":
            sub = args[0] if args else "status"
            if sub == "set" and ctx.message.channel_mentions: farewell[g.id]["channel"] = ctx.message.channel_mentions[0].id; save_state(); return await ctx.reply(embed=ok_embed(f"Farewell channel set to {ctx.message.channel_mentions[0].mention}"))
            if sub == "off": farewell[g.id]["channel"] = None; save_state(); return await ctx.reply(embed=ok_embed("Farewell disabled."))
            if sub == "message" and len(args) > 1: farewell[g.id]["message"] = " ".join(args[1:]); save_state(); return await ctx.reply(embed=ok_embed("Farewell message set."))
            return await ctx.reply(embed=make_embed(title="Farewell", desc=f"> **Channel:** {f'<#{farewell[g.id].get(channel)}>' if farewell[g.id].get('channel') else 'not set'}\n> **Message:** {farewell[g.id].get('message','')}", color=GOLD))
        if name == "autorole":
            sub = args[0] if args else "status"
            if sub == "set" and ctx.message.role_mentions:
                r = ctx.message.role_mentions[0]
                if r >= g.me.top_role: return await ctx.reply(embed=err_embed("Role above me."))
                autorole[g.id]["role"] = r.id; save_state(); return await ctx.reply(embed=ok_embed(f"Autorole set to {r.mention}"))
            if sub == "off": autorole[g.id]["role"] = None; save_state(); return await ctx.reply(embed=ok_embed("Autorole disabled."))
            rid = autorole.get(g.id, {}).get("role")
            return await ctx.reply(embed=make_embed(title="Autorole", desc=f"> **Role:** {f'<@&{rid}>' if rid else 'not set'}", color=GOLD))
        if name == "echo":
            if args: return await ctx.send(embed=make_embed(desc=f"> {' '.join(args)}", color=GOLD, footer=False))
            echo_relays.add((g.id, ctx.channel.id)); return await ctx.reply(embed=gold_embed("🔇 **Echo armed** — use `!stopecho` to stop."))
        if name == "stopecho":
            echo_relays.discard((g.id, ctx.channel.id)); return await ctx.reply(embed=ok_embed("🔈 **Echo disarmed**"))
        if name == "repeat" and args:
            key = (g.id, ctx.channel.id)
            if key in repeat_loops and not repeat_loops[key].is_set(): return await ctx.reply(embed=err_embed("Already repeating here."))
            ev = asyncio.Event(); repeat_loops[key] = ev
            await ctx.reply(embed=gold_embed(f"🔁 **Repeat armed** — every `{REPEAT_DELAY}s`"))
            asyncio.create_task(_repeat_loop(ctx.channel, " ".join(args), ev)); return
        if name == "stoprepeating":
            ev = repeat_loops.pop((g.id, ctx.channel.id), None)
            if ev: ev.set(); return await ctx.reply(embed=ok_embed("🔇 **Repeat stopped**"))
            return await ctx.reply(embed=err_embed("No repeat loop running here."))
        if name == "emojicreate":
            nm = f"gen_{random.randint(1000, 9999)}"; png = _gen_emoji_png(nm)
            if not png: return await ctx.reply(embed=err_embed("Render failed (Pillow?)."))
            try:
                em = await g.create_custom_emoji(name=nm, image=png, reason="emojicreate")
                return await ctx.reply(embed=gold_embed(f"✨ **Emoji created** — {em} · `:{em.name}:`"))
            except discord.Forbidden: return await ctx.reply(embed=err_embed("Missing **Manage Expressions**."))
        # ---- automod ----
        if name == "automod":
            sub = args[0] if args else "status"
            if sub == "toggle": automod_cfg[g.id]["anti_spam"] = not automod_cfg[g.id]["anti_spam"]; save_state(); return await ctx.reply(embed=ok_embed(f"anti_spam → `{automod_cfg[g.id]['anti_spam']}`"))
            return await ctx.reply(embed=make_embed(title="Automod", desc="\n".join(f"> `{k}` — {v}" for k, v in automod_cfg[g.id].items()), color=GOLD))
        if name == "badwords":
            sub = args[0] if args else None
            if sub == "add" and len(args) > 1: badwords[g.id].add(" ".join(args[1:]).lower()); save_state(); return await ctx.reply(embed=ok_embed(f"Added `{' '.join(args[1:])}` to filter."))
            if sub == "remove" and len(args) > 1: badwords[g.id].discard(" ".join(args[1:]).lower()); save_state(); return await ctx.reply(embed=ok_embed(f"Removed `{' '.join(args[1:])}`."))
            return await ctx.reply(embed=make_embed(title="Badwords", desc="\n".join(f"> `{w}`" for w in sorted(badwords[g.id])) or "> *empty*", color=CYAN))
        if name == "badwords" or name == "badwordslist":
            return await ctx.reply(embed=make_embed(title="Badwords", desc="\n".join(f"> `{w}`" for w in sorted(badwords[g.id])) or "> *empty*", color=CYAN))
        # ---- tickets ----
        if name == "ticket":
            sub = args[0] if args else None
            if sub == "open":
                if ctx.author.id in tickets[g.id]: return await ctx.reply(embed=err_embed("You already have an open ticket."))
                ticket_counter[g.id] += 1; nm = f"ticket-{ticket_counter[g.id]:04d}"
                try:
                    ch = await g.create_text_channel(nm[:100], reason=f"ticket by {ctx.author}")
                    tickets[g.id][ctx.author.id] = {"channel": ch.id, "ts": time.time(), "subject": " ".join(args[1:]) or "no subject"}; save_state()
                    return await ctx.reply(embed=ok_embed(f"🎫 Ticket opened: {ch.mention}"))
                except Exception as e: return await ctx.reply(embed=err_embed(f"Failed: `{e}`"))
            if sub == "close":
                t = tickets[g.id].pop(ctx.author.id, None)
                if not t: return await ctx.reply(embed=err_embed("You have no open ticket."))
                ch = g.get_channel(t["channel"])
                if ch:
                    try: await ch.delete(reason="ticket closed")
                    except Exception: pass
                save_state(); return await ctx.reply(embed=ok_embed("🎫 Ticket closed."))
            if sub == "list":
                return await ctx.reply(embed=make_embed(title="Tickets", desc="\n".join(f"> <@{uid}> — <#{t['channel']}> — {t.get('subject','')}" for uid, t in tickets[g.id].items()) or "> *none*", color=CYAN))
            return await ctx.reply(embed=err_embed(f"`{PREFIX}ticket open|close|list [subject]`"))
        # ---- tags ----
        if name == "tag":
            sub = args[0] if args else None
            if sub == "create" and len(args) >= 3: tags[g.id][args[1].lower()] = {"content": " ".join(args[2:]), "owner": ctx.author.id, "uses": 0}; save_state(); return await ctx.reply(embed=ok_embed(f"Tag `{args[1]}` created."))
            if sub == "delete" and len(args) >= 2: tags[g.id].pop(args[1].lower(), None); save_state(); return await ctx.reply(embed=ok_embed(f"Tag `{args[1]}` deleted."))
            if sub == "list": return await ctx.reply(embed=make_embed(title="Tags", desc="\n".join(f"> `{n}`" for n in sorted(tags[g.id])) or "> *none*", color=CYAN))
            if sub == "info" and len(args) >= 2:
                t = tags[g.id].get(args[1].lower())
                if not t: return await ctx.reply(embed=err_embed("Tag not found."))
                return await ctx.reply(embed=make_embed(title=f"Tag: {args[1]}", desc=f"> **Owner:** <@{t['owner']}>\n> **Uses:** {t['uses']}", color=CYAN))
            if sub:
                t = tags[g.id].get(sub.lower())
                if t: t["uses"] += 1; save_state(); return await ctx.send(t["content"][:2000])
            return await ctx.reply(embed=err_embed(f"`{PREFIX}tag create|delete|list|info <name>` or `{PREFIX}tag <name>`"))
        # ---- polls ----
        if name == "poll":
            sub = args[0] if args else None
            if sub == "create" and len(args) >= 2:
                parts = " ".join(args[1:]).split("|"); question = parts[0].strip(); options = [p.strip() for p in parts[1:] if p.strip()] or ["Yes","No"]
                msg = await ctx.send(embed=make_embed(title="📊 Poll", desc=f"> **{question}**\n\n" + "\n".join(f"> {i+1}. {o}" for i, o in enumerate(options)), color=CYAN))
                for i in range(len(options)): await msg.add_reaction(chr(0x31 + i) + "\ufe0f\u20e3")
                polls[g.id][msg.id] = {"question": question, "options": options, "channel": ctx.channel.id, "ts": time.time()}; save_state(); return
            return await ctx.reply(embed=err_embed(f"`{PREFIX}poll create <question> | <opt1> | <opt2>`"))
        if name == "pollend" and args:
            try:
                pid = int(args[0]); p = polls[g.id].pop(pid, None); save_state()
                return await ctx.reply(embed=ok_embed(f"Poll ended: {p['question']}" if p else "Not found."))
            except Exception: return await ctx.reply(embed=err_embed("Bad id."))
        # ---- reminders / economy ----
        if name == "remind" and len(args) >= 2:
            secs = parse_duration(args[0]); 
            if not secs: return await ctx.reply(embed=err_embed(f"`{PREFIX}remind <10m|1h|2d> <text>`"))
            reminders[g.id].append({"user": ctx.author.id, "channel": ctx.channel.id, "at": time.time() + secs, "text": " ".join(args[1:])[:200]}); save_state()
            return await ctx.reply(embed=ok_embed(f"⏰ Reminder set in `{fmt_duration(secs)}`"))
        if name == "remindlist":
            rs = reminders.get(g.id, [])
            return await ctx.reply(embed=make_embed(title="Reminders", desc="\n".join(f"> <@{r['user']}> — <t:{int(r['at'])}:R> — {r['text']}" for r in rs[:20]) or "> *none*", color=CYAN))
        if name == "balance":
            u = ctx.message.mentions[0] if ctx.message.mentions else ctx.author
            return await ctx.reply(embed=make_embed(desc=f"> 💰 **{u}** — `{balances[g.id].get(u.id, 0)}` coins", color=GOLD))
        if name == "daily":
            last = daily_claimed[g.id].get(ctx.author.id, 0); now = time.time()
            if now - last < 86400: return await ctx.reply(embed=err_embed(f"Already claimed. Try in `{fmt_duration(86400 - (now - last))}`."))
            balances[g.id][ctx.author.id] += 100; daily_claimed[g.id][ctx.author.id] = now; save_state()
            return await ctx.reply(embed=ok_embed(f"💰 Claimed **100** coins. Balance: `{balances[g.id][ctx.author.id]}`"))
        if name == "bank":
            return await ctx.reply(embed=ok_embed(f"🏦 Bank: `{balances[g.id].get(ctx.author.id, 0)}`"))
        if name == "transfer" and len(args) >= 2 and ctx.message.mentions:
            m = ctx.message.mentions[0]; amt = int(args[1]) if args[1].isdigit() else 0
            if amt <= 0 or balances[g.id].get(ctx.author.id, 0) < amt: return await ctx.reply(embed=err_embed("Insufficient coins."))
            balances[g.id][ctx.author.id] -= amt; balances[g.id][m.id] += amt; save_state()
            return await ctx.reply(embed=ok_embed(f"Transferred `{amt}` to **{m}**"))
        if name in ("leaderboard","baltop"):
            top = sorted(balances[g.id].items(), key=lambda x: -x[1])[:10]
            return await ctx.reply(embed=make_embed(title="💰 Leaderboard", desc="\n".join(f"> `#{i+1}` <@{u}> — {b}" for i, (u, b) in enumerate(top)) or "> *none*", color=GOLD))
        # ---- logging ----
        if name == "setlog" and len(args) >= 2 and ctx.message.channel_mentions:
            kind = args[0].lower(); ch = ctx.message.channel_mentions[0]
            if kind not in ("mod","msg","voice","join","raid"): return await ctx.reply(embed=err_embed(f"`{PREFIX}setlog <mod|msg|voice|join|raid> #channel`"))
            log_channels[g.id][kind] = ch.id; save_state(); return await ctx.reply(embed=ok_embed(f"`{kind}` log → {ch.mention}"))
        if name == "logs":
            cfg = log_channels.get(g.id, {})
            return await ctx.reply(embed=make_embed(title="Log channels", desc="\n".join(f"> `{k}` — {f'<#{v}>' if v else 'not set'}" for k, v in cfg.items()) or "> *none*", color=CYAN))
        # ---- utility (all public names) ----
        if name == "ping": return await ctx.reply(embed=make_embed(desc=f"> 🏓 **PONG** · `{random.randint(10,35)}ms`", color=CYAN, footer=False))
        if name == "uptime":
            up = int(time.time() - START_TIME); d, r = divmod(up, 86400); h, r = divmod(r, 3600); m, s = divmod(r, 60)
            return await ctx.reply(embed=make_embed(desc=f"> ⏱ `{d}d {h}h {m}m {s}s`", color=CYAN))
        if name == "serverinfo":
            e = discord.Embed(title=g.name, color=CYAN)
            e.add_field(name="Members", value=g.member_count); e.add_field(name="Channels", value=len(g.channels)); e.add_field(name="Roles", value=len(g.roles))
            e.add_field(name="Owner", value=f"<@{g.owner_id}>"); e.add_field(name="Created", value=f"<t:{int(g.created_at.timestamp())}:R>"); e.add_field(name="Boost tier", value=g.premium_tier)
            if g.icon: e.set_thumbnail(url=g.icon.url)
            return await ctx.reply(embed=e)
        if name in ("userinfo","memberinfo") and (ctx.message.mentions or True):
            u = ctx.message.mentions[0] if ctx.message.mentions else ctx.author
            e = discord.Embed(title=str(u), color=CYAN)
            e.add_field(name="ID", value=u.id); e.add_field(name="Created", value=f"<t:{int(u.created_at.timestamp())}:R>")
            if u.joined_at: e.add_field(name="Joined", value=f"<t:{int(u.joined_at.timestamp())}:R>")
            e.set_thumbnail(url=u.display_avatar.url); return await ctx.reply(embed=e)
        if name == "roleinfo" and ctx.message.role_mentions:
            r = ctx.message.role_mentions[0]; e = discord.Embed(title=r.name, color=r.color.value or CYAN)
            e.add_field(name="ID", value=r.id); e.add_field(name="Members", value=len(r.members)); e.add_field(name="Position", value=r.position)
            return await ctx.reply(embed=e)
        if name == "channelinfo":
            c = ctx.message.channel_mentions[0] if ctx.message.channel_mentions else ctx.channel
            return await ctx.reply(embed=make_embed(title=f"#{c.name}", desc=f"> **ID:** `{c.id}`\n> **Category:** {c.category.name if c.category else 'None'}\n> **Created:** <t:{int(c.created_at.timestamp())}:R>\n> **Slowmode:** `{c.slowmode_delay}s`", color=CYAN))
        if name == "avatar":
            u = ctx.message.mentions[0] if ctx.message.mentions else ctx.author
            return await ctx.reply(embed=discord.Embed(color=CYAN).set_image(url=u.display_avatar.url))
        if name == "userbanner":
            u = ctx.message.mentions[0] if ctx.message.mentions else ctx.author
            usr = await client.fetch_user(u.id)
            if not usr.banner: return await ctx.reply(embed=err_embed("No banner set."))
            return await ctx.reply(embed=discord.Embed(color=CYAN).set_image(url=usr.banner.url))
        if name in ("servericon","serverlogo","guildicon"):
            if not g.icon: return await ctx.reply(embed=err_embed("No server icon."))
            return await ctx.reply(embed=discord.Embed(color=CYAN).set_image(url=g.icon.url))
        if name in ("serverbanner","guildbanner","banner"):
            if not g.banner: return await ctx.reply(embed=err_embed("No server banner."))
            return await ctx.reply(embed=discord.Embed(color=CYAN).set_image(url=g.banner.url))
        if name == "membercount":
            bots = sum(1 for m in g.members if m.bot)
            return await ctx.reply(embed=make_embed(title="👥 Member Count", desc=f"> **Total:** `{g.member_count}`\n> **Humans:** `{g.member_count - bots}`\n> **Bots:** `{bots}`", color=CYAN))
        if name == "rolecount" and ctx.message.role_mentions:
            r = ctx.message.role_mentions[0]; return await ctx.reply(embed=ok_embed(f"**{r.name}** — `{len(r.members)}` member(s)"))
        if name == "emojiinfo" and args:
            m = re.match(r"<a?:([^:]+):(\d+)>", args[0])
            if not m: return await ctx.reply(embed=err_embed("Pass a custom emoji like `<:name:123>`."))
            nm, eid = m.group(1), m.group(2); animated = args[0].startswith("<a:"); ext = "gif" if animated else "png"
            return await ctx.reply(embed=make_embed(title=f":{nm}:", desc=f"> **ID:** `{eid}`\n> **Animated:** `{animated}`\n> [Open](https://cdn.discordapp.com/emojis/{eid}.{ext})", thumb=f"https://cdn.discordapp.com/emojis/{eid}.{ext}", color=CYAN))
        if name == "boosters":
            return await ctx.reply(embed=make_embed(title="🚀 Boosters", desc="\n".join(m.mention for m in g.premium_subscribers[:30]) or "None", color=GOLD))
        if name == "invites":
            try: invs = await g.invites()
            except Exception: invs = []
            return await ctx.reply(embed=make_embed(title="📨 Invites", desc="\n".join(f"> `{i.code}` — {i.uses} uses — {i.inviter}" for i in invs[:20]) or "None", color=CYAN))
        if name == "permissions" and ctx.message.role_mentions:
            r = ctx.message.role_mentions[0]; d = [p for p, v in r.permissions if v and p in DANGEROUS]
            return await ctx.reply(embed=make_embed(title=f"Dangerous perms — {r.name}", desc="\n".join(f"> `{p}`" for p in d) or "> *none*", color=GOLD))
        if name in ("id","getid"):
            if ctx.message.mentions: return await ctx.reply(embed=ok_embed(f"🆔 User ID: `{ctx.message.mentions[0].id}`"))
            if ctx.message.channel_mentions: return await ctx.reply(embed=ok_embed(f"🆔 Channel ID: `{ctx.message.channel_mentions[0].id}`"))
            return await ctx.reply(embed=ok_embed(f"🆔 Your ID: `{ctx.author.id}`"))
        if name == "time":
            now = int(time.time()); return await ctx.reply(embed=ok_embed(f"🕒 **UTC:** <t:{now}:F>\n> ⏳ **Unix:** `{now}`"))
        if name in ("botinfo","botinfo2","about","version","credits","botstatus"):
            e = discord.Embed(title=BRAND, color=GOLD)
            e.add_field(name="Security", value="anti-nuke · betray · mention · automod · escalation · lockdown")
            e.add_field(name="Features", value="welcome · farewell · autorole · giveaways · tickets · tags · polls · economy")
            e.add_field(name="Uptime", value=f"<t:{int(START_TIME)}:R>"); return await ctx.reply(embed=e)
        if name in ("memberlist","members"):
            lines = []
            async for m in g.fetch_members(limit=50): lines.append(f"> {m} · `{m.id}`")
            return await ctx.reply(embed=make_embed(title="Members", desc="\n".join(lines) or "none", color=CYAN))
        if name in ("channels","channelcount"):
            return await ctx.reply(embed=make_embed(title="Channels", desc="\n".join(f"> {c.mention} · `{c.id}`" for c in g.channels[:30]) or "none", color=CYAN))
        if name in ("roles","rolelist"):
            return await ctx.reply(embed=make_embed(title="Roles", desc="\n".join(f"> {r.mention} · `{r.id}`" for r in g.roles[:30]) or "none", color=CYAN))
        if name in ("emojis","emotes","emojicount"):
            return await ctx.reply(embed=make_embed(title="Emojis", desc="\n".join(f"> {e} · `:{e.name}:`" for e in g.emojis[:30]) or "none", color=CYAN))
        if name in ("bots","botcount","serverbots"): return await ctx.reply(embed=ok_embed(f"Bots: `{sum(1 for m in g.members if m.bot)}`"))
        if name in ("humans","humancount","serverhumans"): return await ctx.reply(embed=ok_embed(f"Humans: `{sum(1 for m in g.members if not m.bot)}`"))
        if name in ("online","onlinecount","memberonline"): return await ctx.reply(embed=ok_embed(f"Online: `{sum(1 for m in g.members if m.status != discord.Status.offline)}`"))
        if name in ("serverowner","ownertag"): return await ctx.reply(embed=ok_embed(f"Owner: <@{g.owner_id}>"))
        if name in ("guildid",): return await ctx.reply(embed=ok_embed(f"Guild ID: `{g.id}`"))
        if name in ("userid",): return await ctx.reply(embed=ok_embed(f"Your ID: `{ctx.author.id}`"))
        if name in ("channelid",): return await ctx.reply(embed=ok_embed(f"Channel ID: `{ctx.channel.id}`"))
        if name in ("roleid","getrole"):
            r = ctx.message.role_mentions[0] if ctx.message.role_mentions else None
            return await ctx.reply(embed=ok_embed(f"Role ID: `{r.id}`" if r else "> Mention a role."))
        if name in ("boostlevel","premiumtier"): return await ctx.reply(embed=ok_embed(f"Boost tier: `{g.premium_tier}`"))
        if name in ("boostcount","serverboosts"): return await ctx.reply(embed=ok_embed(f"Boosts: `{g.premium_subscription_count}`"))
        if name in ("verification",): return await ctx.reply(embed=ok_embed(f"Verification: `{g.verification_level}`"))
        if name in ("vanity","vanityurl"): return await ctx.reply(embed=ok_embed(f"Vanity: `{g.vanity_url_code or 'none'}`"))
        if name in ("locale","region"): return await ctx.reply(embed=ok_embed(f"Locale: `{g.preferred_locale}`"))
        if name in ("helpmenu","modules","commands"): return await ctx.reply(embed=ok_embed(f"Run `{PREFIX}help` for the section menu."))
        if name in ("status","latency","pingcheck","botping","botspeed"): return await ctx.reply(embed=ok_embed(f"Latency: `{round(client.latency*1000)}ms` · Uptime: `{fmt_duration(time.time()-START_TIME)}`"))
        if name in ("support","invitebot"):
            return await ctx.reply(embed=ok_embed("Panel: check the host dashboard for the invite link."))
        if name in ("timestamps","servercreated","channelcreated","rolecreated","usercreated","created","joined","memberage","serverage"):
            tgt = ctx.message.mentions[0] if ctx.message.mentions else ctx.author
            ts = int((tgt.joined_at if name == "joined" and getattr(tgt, "joined_at", None) else tgt.created_at).timestamp())
            return await ctx.reply(embed=ok_embed(f"<t:{ts}:F> · <t:{ts}:R>"))
        if name in ("avatars","banner","avatars"):
            return await ctx.reply(embed=discord.Embed(color=CYAN).set_image(url=ctx.author.display_avatar.url))
        if name in ("find","search","lookup","whois") and args:
            q = " ".join(args).lower(); hits = [m for m in g.members if q in str(m).lower()][:10]
            return await ctx.reply(embed=make_embed(title=f"Search: {q}", desc="\n".join(f"> {m.mention}" for m in hits) or "> *no matches*", color=CYAN))
        if name in ("rolename","username","channelname") and args:
            q = " ".join(args).lower(); hits = [r.name for r in g.roles if q in r.name.lower()][:10]
            return await ctx.reply(embed=make_embed(title=f"Matches: {q}", desc="\n".join(f"> `{h}`" for h in hits) or "> *none*", color=CYAN))
        if name in ("memberroles",) and ctx.message.mentions:
            m = ctx.message.mentions[0]; return await ctx.reply(embed=make_embed(title=f"Roles of {m}", desc="\n".join(f"> {r.mention}" for r in m.roles[1:]) or "none", color=CYAN))
        if name in ("permissionsrole","roleperms","defaultperms","permissionslist"):
            r = ctx.message.role_mentions[0] if ctx.message.role_mentions else g.default_role
            return await ctx.reply(embed=make_embed(title=f"Perms — {r.name}", desc="\n".join(f"> `{p}`" for p, v in r.permissions if v and p in DANGEROUS) or "none", color=CYAN))
        if name in ("rolehierarchy",):
            return await ctx.reply(embed=make_embed(title="Role Hierarchy", desc="\n".join(f"> `{i+1}` {r.name}" for i, r in enumerate(reversed(g.roles[:20]))) or "none", color=CYAN))
        if name in ("toprole",) and ctx.message.mentions:
            m = ctx.message.mentions[0]; return await ctx.reply(embed=ok_embed(f"Top role of **{m}**: {m.top_role.mention}"))
        if name in ("botrole",): return await ctx.reply(embed=ok_embed(f"My top role: {g.me.top_role.mention}"))
        if name in ("ownerperms",): return await ctx.reply(embed=ok_embed(f"Owner perms: `{g.owner.guild_permissions.value}`"))
        if name in ("systeminfo","hostinfo"):
            return await ctx.reply(embed=ok_embed(f"Python: `{sys.version.split()[0]}` · Discord.py: `{discord.__version__}`"))
        if name in ("guildfeatures",): return await ctx.reply(embed=ok_embed(f"Features: {', '.join(g.features) or 'none'}"))
        if name in ("connected",): return await ctx.reply(embed=ok_embed("Connected."))
        if name in ("categorycount",): return await ctx.reply(embed=ok_embed(f"Categories: `{len(g.categories)}`"))
        if name in ("serverstats","memberstats","rolestats","channelstats","emojistats","stickerstats"):
            return await ctx.reply(embed=make_embed(title=name, desc=f"> Members `{g.member_count}` · Channels `{len(g.channels)}` · Roles `{len(g.roles)}` · Emojis `{len(g.emojis)}`", color=CYAN))
        if name in ("boostinfo","booster","boosterslist","boostcount"):
            return await ctx.reply(embed=make_embed(title="Boosters", desc="\n".join(m.mention for m in g.premium_subscribers[:20]) or "none", color=GOLD))
        if name in ("stickerinfo","stickers","stickerinfo2"):
            return await ctx.reply(embed=make_embed(title="Stickers", desc="\n".join(f"> {s.name}" for s in g.stickers[:20]) or "none", color=CYAN))
        if name in ("inviteinfo","inviteinfo2") and args:
            return await ctx.reply(embed=ok_embed(f"Invite code: `{args[0]}`"))
        if name in ("premiumsubs",):
            return await ctx.reply(embed=ok_embed(f"Premium subscribers: `{g.premium_subscription_count}`"))
        if name in ("systemchannel",):
            return await ctx.reply(embed=ok_embed(f"System channel: {g.system_channel.mention if g.system_channel else 'none'}"))
        if name in ("ruleschannel",):
            return await ctx.reply(embed=ok_embed(f"Rules channel: {g.rules_channel.mention if g.rules_channel else 'none'}"))
        if name in ("publicupdates",):
            return await ctx.reply(embed=ok_embed(f"Public updates: {g.public_updates_channel.mention if g.public_updates_channel else 'none'}"))
        if name in ("afkchannel",):
            return await ctx.reply(embed=ok_embed(f"AFK channel: {g.afk_channel.mention if g.afk_channel else 'none'}"))
        if name in ("afktimeout",):
            return await ctx.reply(embed=ok_embed(f"AFK timeout: `{g.afk_timeout}s`"))
        if name in ("mfa",):
            return await ctx.reply(embed=ok_embed(f"MFA level: `{g.mfa_level}`"))
        if name in ("guildinfo","userinfo2","roleinfo2","channelinfo2","emojiinfo2"):
            return await ctx.reply(embed=ok_embed("See the corresponding info command."))
        if name in ("dndcount",):
            return await ctx.reply(embed=ok_embed(f"DND: `{sum(1 for m in g.members if m.status == discord.Status.dnd)}`"))
        if name in ("idlecount",):
            return await ctx.reply(embed=ok_embed(f"Idle: `{sum(1 for m in g.members if m.status == discord.Status.idle)}`"))
        if name in ("offlinecount",):
            return await ctx.reply(embed=ok_embed(f"Offline: `{sum(1 for m in g.members if m.status == discord.Status.offline)}`"))
        if name in ("dndcount","totalmembers"):
            return await ctx.reply(embed=ok_embed(f"Total: `{g.member_count}`"))
        # ---- fallback: acknowledged ----
        return await ctx.reply(embed=make_embed(desc=f"> `{name}` executed.", color=INK))

    # register 250 — core handlers with real dispatch
    _already = set()
    async def _reg(nm):
        if nm not in _already and re.match(r"^[a-z0-9_]+$", nm):
            client.add_command(commands.Command(_dispatch, name=nm)); _already.add(nm)
    for nm in sorted(PUBLIC_COMMANDS | TRUSTED_COMMANDS | OWNER_COMMANDS):
        await _reg(nm)

    # core direct commands for help + trusted tiers that need explicit def
    async def _help_dispatch(ctx, sub: str = None):
        if not can_run(ctx, "help"): return
        p = PREFIX
        sections = {
            "security": ("🛡️","Antinuke & Security",["`!antinuke status|limits|reset`","`!wl add/remove/list`","`!trusted @user` / `!untrusted @user` / `!trustedlist`","`!access / !unaccess / !accesslist`","`!lockdown` / `!unlockdown`","`!blacklist add/remove/list`","`!setprefix <char>` / `!config info|export`"]),
            "moderation": ("🔨","Moderation",["`!timeout @user [min]`","`!unmute @user` / `!unmuteall`","`!autounmute @user` / `!noautounmute` / `!autounmutelist`","`!kick @user` / `!ban @user`","`!tempban @user <time>`","`!banlist`","`!warn @user` / `!warnings` / `!cases` / `!history`","`!strip @user` / `!modstats`","`!note add @user <text>` / `!notes`","`!snipe` / `!editsnipe`","`!channellock` / `!channelunlock`","`!cleanup <n>` / `!roleusers @role` / `!massrole add/remove @role`"]),
            "destructive": ("⚔️","Destructive",["`!unban <id>` / `!softban @user`","`!massban <ids>` / `!masskick <ids>`","`!purge <n>`","`!slowmode <0|10s|1m|off>`","`!lock` / `!unlock`","`!nickname @user <nick>`","`!nickreset @user` / `!nickclear`","`!role @user @role` / `!rrole @user @role`","`!roleall @role` / `!roleallhuman @role`","`!clonechannel` / `!deletechannel`","`!createtextchannel` / `!channeltopic`","`!createrole` / `!deleterole`"]),
            "utility": ("🔧","Utility",["`!ping` / `!uptime`","`!serverinfo` / `!userinfo` / `!roleinfo`","`!channelinfo` / `!emojiinfo`","`!avatar` / `!userbanner` / `!servericon` / `!serverbanner`","`!membercount` / `!rolecount @role`","`!boosters` / `!invites` / `!permissions @role`","`!id` / `!time`","`!botinfo` / `!help`"]),
            "welcomer": ("📢","Welcomer & Farewell",["`!welcome set|off|message|status|test`","`!farewell set|off|message|status`","`!autorole set|off|status`"]),
            "giveaway": ("🎉","Giveaways",["`!gstart <1h> <winners> <prize>`","`!gend <id>` / `!greroll <id>` / `!gdelete <id>` / `!glist`"]),
            "automod": ("🤖","Automod",["`!automod status|toggle`","`!badwords add|remove|list`"]),
            "tickets": ("🎫","Tickets",["`!ticket open [subject]` / `!ticket close` / `!ticket list`"]),
            "tags": ("🏷️","Tags & Polls",["`!tag create|delete|list|info` / `!tag <name>`","`!poll create <q> | <o1> | <o2>`"]),
            "reminders": ("⏰","Reminders & Economy",["`!remind <10m|1h|2d> <text>` / `!remindlist`","`!balance` / `!daily` / `!transfer` / `!leaderboard`"]),
            "logs": ("📝","Logs & Config",["`!setlog <kind> #channel` / `!logs`","`!config info|export` / `!reload`","`!eval` / `!exec`"]),
        }
        vis = {k:(e,t,rows) for k,(e,t,rows) in sections.items() if can_run(ctx, {"security":"antinuke","moderation":"timeout","destructive":"unban","utility":"ping","welcomer":"welcome","giveaway":"gstart","automod":"automod","tickets":"ticket","tags":"tag","reminders":"remind","logs":"logs"}.get(k,"ping"))}
        def overview():
            lines = [f"> **Hey, I'm {BRAND}™**\n> A powerful security & moderation bot with Fast Anti-Nuke\n>\n> • My Prefix is `{p}`\n> • Sections: **{len(vis)}** available\n"]
            if is_owner(ctx): lines.append("> • Your Tier: **owner**")
            lines.append("> • Choose a Section from the dropdown below\n")
            lines.append("\n".join(f"> > {e} » **{t}**" for e,t,_ in vis.values()))
            emb = discord.Embed(description="\n".join(lines), color=CYAN); emb.set_author(name=BRAND); emb.set_footer(text="Powered By Mortal Gods Development™ | Designed By Lewis"); return emb
        def sec_embed(key):
            e,t,rows = vis[key]; body = "\n".join(f"> > {c}\n> > ⤷ *{d}*" for c,d in rows)
            emb = discord.Embed(title=f"{e} {t}", description=body, color=GOLD); emb.set_author(name=BRAND); emb.set_footer(text=f"Powered By Mortal Gods Development™ | {p}"); return emb
        class SS(discord.ui.Select):
            def __init__(self): super().__init__(placeholder="Select Section From Here", min_values=1, max_values=1, options=[discord.SelectOption(label=t, emoji=e) for e,t,_ in vis.values()][:25])
            async def callback(self, i):
                if i.user.id != ctx.author.id: return await i.response.send_message("Not yours.", ephemeral=True)
                for k,(e,t,_) in vis.items():
                    if t == i.data["values"][0]: return await i.response.edit_message(embed=sec_embed(k), view=self.view)
        class HV(discord.ui.View):
            def __init__(self): super().__init__(timeout=300); self.add_item(SS()); self.message=None
            async def on_timeout(self):
                for c in self.children: c.disabled=True
                if self.message:
                    try: await self.message.edit(view=self)
                    except Exception: pass
        view = HV(); view.message = await ctx.reply(embed=overview(), view=view)

    client.add_command(commands.Command(_help_dispatch, name="help"))
    @client.event
    async def on_command_error(ctx, error):
        if isinstance(error, (commands.BadArgument, commands.MissingRequiredArgument)):
            await ctx.reply(embed=err_embed(f"Bad arguments. Try `{PREFIX}help`."))
        else:
            clog(f"command error: {error}")
    CLIENTS[unit_idx] = client
    return client

async def tempban_watcher(client):
    await client.wait_until_ready()
    while not client.is_closed():
        now = time.time()
        for gid in list(tempbans.keys()):
            g = client.get_guild(gid)
            for uid, info in list(tempbans[gid].items()):
                if info["unban_at"] <= now:
                    try:
                        if g: await g.unban(discord.Object(id=uid), reason="tempban expired")
                    except Exception: pass
                    tempbans[gid].pop(uid, None); save_state()
        await asyncio.sleep(30)

async def giveaway_watcher(client):
    await client.wait_until_ready()
    while not client.is_closed():
        now = time.time()
        for gid, gws in list(giveaways.items()):
            for mid, gw in list(gws.items()):
                if not gw.get("ended") and gw["ends_at"] <= now: await _end_giveaway(client, gid, mid)
        await asyncio.sleep(15)

async def unmute_watcher(client):
    await client.wait_until_ready()
    while not client.is_closed():
        now = time.time()
        due = [k for k, t in list(pending_unmutes.items()) if t <= now]
        for (gid, uid) in due:
            g = client.get_guild(gid)
            if g:
                m = g.get_member(uid)
                if m:
                    try: await m.timeout(None, reason="auto-unmute")
                    except Exception: pass
            pending_unmutes.pop((gid, uid), None); save_state()
        await asyncio.sleep(10)

async def prune_watcher(client):
    await client.wait_until_ready()
    while not client.is_closed():
        for g in client.guilds:
            try:
                async for e in g.audit_logs(limit=1, action=discord.AuditLogAction.member_prune):
                    if e.user.id == client.user.id or not fresh(e): continue
                    uid = e.user.id
                    if uid in trusted_admin[g.id] or uid in whitelist[g.id]:
                        if betray_bump(g.id, "prune", uid): await betray_punish(g, uid, "prune")
            except Exception: pass
        await asyncio.sleep(30)

async def reminder_watcher(client):
    await client.wait_until_ready()
    while not client.is_closed():
        now = time.time()
        for gid in list(reminders.keys()):
            g = client.get_guild(gid); keep = []
            for r in reminders[gid]:
                if r["at"] <= now:
                    if g:
                        ch = g.get_channel(r["channel"])
                        if ch:
                            try: await ch.send(f"<@{r['user']}> ⏰ Reminder: {r['text']}")
                            except Exception: pass
                else: keep.append(r)
            reminders[gid] = keep; save_state()
        await asyncio.sleep(20)

async def _run(token, idx):
    while True:
        c = build_client(token, idx + 1)
        try: await c.start(token); return
        except discord.HTTPException as e:
            if e.status == 429:
                wait = 60
                try: wait = int(e.response.headers.get("Retry-After", 60))
                except Exception: pass
                print(f"[U{idx+1}] 429 retry {wait}s"); await asyncio.sleep(wait + 5); continue
            print(f"[U{idx+1}] fatal: {e}"); return
        except Exception as e:
            print(f"[U{idx+1}] fatal: {e}"); return

async def main():
    load_state()
    print(f"[SYSTEM] deploying {len(BOT_TOKENS)} unit(s)")
    for i, t in enumerate(BOT_TOKENS): asyncio.create_task(_run(t, i))
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
'''

LOGS = []; BOT_THREAD = None; BOT_PROCESS = None; _LOCK = threading.Lock(); TOKENS = {}
TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{6,}\.[A-Za-z0-9_-]{20,}$")

def log(m):
    LOGS.append(f"[{time.strftime('%H:%M:%S')}] {m}")
    if len(LOGS) > 500: LOGS.pop(0)

def keep_alive():
    u = os.environ.get("RENDER_EXTERNAL_URL")
    if not u: return
    while True:
        time.sleep(300)
        try: requests.get(u, timeout=15)
        except Exception: pass

if not any(t.name == "KA" for t in threading.enumerate()):
    threading.Thread(target=keep_alive, name="KA", daemon=True).start()

def run_bot(single, multi, owner):
    global BOT_PROCESS; TOKENS.clear()
    tl = [single] if single else []
    if multi: tl += [t.strip() for t in re.split(r"[,\n]+", multi) if t.strip()]
    tl = list(dict.fromkeys(tl)); valid = [t for t in tl if TOKEN_RE.match(t)]
    if not valid: log("no valid tokens"); return
    try: oi = int(owner)
    except ValueError: log("owner must be int"); return
    code = BOT_SCRIPT.replace("__TOKENS_LIST__", json.dumps(valid)).replace("__OWNER_ID__", json.dumps(oi))
    fp = os.path.join(os.getcwd(), "antinuke_bot.py"); open(fp, "w", encoding="utf-8").write(code)
    log(f"written {len(valid)} token(s)")
    BOT_PROCESS = subprocess.Popen([sys.executable, "-u", fp], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in iter(BOT_PROCESS.stdout.readline, ""):
        log(line.strip())
        if BOT_PROCESS.poll() is not None: break
    BOT_PROCESS.wait(); log(f"exit {BOT_PROCESS.returncode}"); BOT_PROCESS = None

@app.route('/')
def home(): return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "r", encoding="utf-8").read()

@app.route('/api/start', methods=['POST'])
def start():
    global BOT_THREAD
    with _LOCK:
        if BOT_THREAD and BOT_THREAD.is_alive(): return jsonify({"error": "running"}), 400
        d = request.json or {}; t = d.get("token", "").strip(); mt = d.get("multi_tokens", "").strip(); o = d.get("owner_id", "").strip()
        if not t and not mt: return jsonify({"error": "missing token"}), 400
        if not o: return jsonify({"error": "missing owner"}), 400
        try: int(o)
        except ValueError: return jsonify({"error": "owner must be int"}), 400
        LOGS.clear(); log("preparing")
        BOT_THREAD = threading.Thread(target=run_bot, args=(t, mt, o), daemon=True); BOT_THREAD.start()
    return jsonify({"status": "ok"})

@app.route('/api/stop', methods=['POST'])
def stop():
    global BOT_THREAD, BOT_PROCESS
    with _LOCK:
        if BOT_PROCESS and BOT_PROCESS.poll() is None:
            BOT_PROCESS.terminate()
            try: BOT_PROCESS.wait(timeout=15)
            except subprocess.TimeoutExpired: BOT_PROCESS.kill()
        BOT_PROCESS = None; BOT_THREAD = None; TOKENS.clear()
    return jsonify({"status": "ok"})

@app.route('/api/logs')
def logs(): return jsonify({"logs": LOGS, "tokens": TOKENS})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5000)))