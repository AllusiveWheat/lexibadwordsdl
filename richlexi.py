# """Same as the table_movie.py but uses Live to update"""
# EEEEEEEEEEE
# import time
# from contextlib import contextmanager

# from rich import box
# from rich.align import Align
# from rich.console import Console
# from rich.live import Live
# from rich.table import Table
# from rich.text import Text

# TABLE_DATA = [
#     [
#         "May 25, 1977",
#         "Star Wars Ep. [b]IV[/]: [i]A New Hope",
#         "$11,000,000",
#         "$1,554,475",
#         "$775,398,007",
#     ],
#     [
#         "May 21, 1980",
#         "Star Wars Ep. [b]V[/]: [i]The Empire Strikes Back",
#         "$23,000,000",
#         "$4,910,483",
#         "$547,969,004",
#     ],
#     [
#         "May 25, 1983",
#         "Star Wars Ep. [b]VI[/b]: [i]Return of the Jedi",
#         "$32,500,000",
#         "$23,019,618",
#         "$475,106,177",
#     ],
#     [
#         "May 19, 1999",
#         "Star Wars Ep. [b]I[/b]: [i]The phantom Menace",
#         "$115,000,000",
#         "$64,810,870",
#         "$1,027,044,677",
#     ],
#     [
#         "May 16, 2002",
#         "Star Wars Ep. [b]II[/b]: [i]Attack of the Clones",
#         "$115,000,000",
#         "$80,027,814",
#         "$656,695,615",
#     ],
#     [
#         "May 19, 2005",
#         "Star Wars Ep. [b]III[/b]: [i]Revenge of the Sith",
#         "$115,500,000",
#         "$380,270,577",
#         "$848,998,877",
#     ],
# ]

# console = Console()

# BEAT_TIME = 0.004


# @contextmanager
# def beat(length: int = 1) -> None:
#     yield
#     time.sleep(length * BEAT_TIME)


# table = Table(show_footer=False)
# table_centered = Align.center(table)
# console.clear()

# with Live(table_centered, console=console, screen=False, refresh_per_second=20):
#     with beat(10) as f:
#         table.add_column(f"{f} Release Date", no_wrap=True)
#     with beat(10):
#         table.add_column("Title", Text.from_markup("[b]Total", justify="right"))

#     with beat(10):
#         table.add_column("Budget", "[u]$412,000,000", no_wrap=True)

#     with beat(10):
#         table.add_column("Opening Weekend", "[u]$577,703,455", no_wrap=True)

#     with beat(10):
#         table.add_column("Box Office", "[u]$4,331,212,357", no_wrap=True)

#     with beat(10):
#         table.title = "Star Wars Box Office"

#     with beat(10):
#         table.title = (
#             "[not italic]:popcorn:[/] Star Wars Box Office [not italic]:popcorn:[/]"
#         )

#     with beat(10):
#         table.caption = "Made with Rich"

#     with beat(10):
#         table.caption = "Made with [b]Rich[/b]"

#     with beat(10):
#         table.caption = "Made with [b magenta not dim]Rich[/]"

#     for row in TABLE_DATA:
#         with beat(10):
#             table.add_row(*row)

#     with beat(10):
#         table.show_footer = True

#     table_width = console.measure(table).maximum

#     with beat(10):
#         table.columns[2].justify = "right"

#     with beat(10):
#         table.columns[3].justify = "right"

#     with beat(10):
#         table.columns[4].justify = "right"

#     with beat(10):
#         table.columns[2].header_style = "bold red"

#     with beat(10):
#         table.columns[3].header_style = "bold green"

#     with beat(10):
#         table.columns[4].header_style = "bold blue"

#     with beat(10):
#         table.columns[2].style = "red"

#     with beat(10):
#         table.columns[3].style = "green"

#     with beat(10):
#         table.columns[4].style = "blue"

#     with beat(10):
#         table.columns[0].style = "cyan"
#         table.columns[0].header_style = "bold cyan"

#     with beat(10):
#         table.columns[1].style = "magenta"
#         table.columns[1].header_style = "bold magenta"

#     with beat(10):
#         table.columns[2].footer_style = "bright_red"

#     with beat(10):
#         table.columns[3].footer_style = "bright_green"

#     with beat(10):
#         table.columns[4].footer_style = "bright_blue"

#     with beat(10):
#         table.row_styles = ["none", "dim"]

#     with beat(10):
#         table.border_style = "bright_yellow"

#     for box_style in [
#         box.SQUARE,
#         box.MINIMAL,
#         box.SIMPLE,
#         box.SIMPLE_HEAD,
#     ]:
#         with beat(10):
#             table.box = box_style
#     print("edge here")
#     with beat(10):
#         table.pad_edge = False
#     print("woag")
#     original_width = console.measure(table).maximum

#     for width in range(original_width, console.width, 2):
#         with beat(1):
#             table.width = width

#     for width in range(console.width, original_width, -2):
#         with beat(1):
#             table.width = width

#     for width in range(original_width, 90, -2):
#         with beat(1):
#             table.width = width

#     for width in range(90, original_width + 1, 2):
#         with beat(1):
#             table.width = width

#     with beat(2):
#         table.width = None
#     print(table.rows[0])
#     print(list(table.columns[0].cells))
#     table.columns[0].cells[0] = "Pants"

import random
import time
import threading
from rich.live import Live
from rich.table import Column, Table
from rich.progress import Progress, MofNCompleteColumn, TextColumn ,BarColumn,TaskProgressColumn,ProgressColumn
from rich.text import Text
from copy import copy
import itertools
lock = threading.Lock()
callbacks = {}
def on(thing,sync="thread"):
    def fancything(function):
        global callbacks
        callbacks.setdefault(thing, []).append({"func":function,"sync":sync})
        return function
    return fancything

def callback(name,*stuff,**morestuff):
    global callbacks
    for callback in callbacks.get(name,[]):
        if callback["sync"] == "thread":
            threading.Thread(target=callback["func"],daemon=True,args=(*stuff,),kwargs=morestuff).start()
class LastSeenColumn(ProgressColumn):
    def render(self, task):
        seconds = max(0, int(time.time()) - task.fields["lastseen"])
        now = time.time()
        cutoff = min(60,task.fields["demos"] and now-task.fields["demos"][0] or 60)
        # persecond = f"{len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["demos"])))/cutoff:.2f}"
        return Text(f"seen {seconds:>3}s ago {len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["demos"])))/cutoff:.2f} demos/s")
class TaskBarColumn(BarColumn):
    def render(self, task):
        bar = super().render(task)
        if "complete_style" in task.fields:
            bar.complete_style = bar.finished_style = task.fields["complete_style"]
        return bar


class Statsstuff(ProgressColumn):
    def render(self, task):
        # seconds = max(0, int(time.time()) - task.fields["savedata"]["demos"])
        now = time.time()
        if not task.fields["savedata"]:
            return Text("waiting for data")
        cutoff = min(90,task.fields["savedata"]["demos"] and now-task.fields["savedata"]["demos"][0] or 60)
        persecond = f"{len(list(itertools.dropwhile(lambda x: x < now - cutoff,task.fields["savedata"]["demos"])))/cutoff:>3.2f}"
        behind = " ".join([str(int(task.fields["savedata"]["timestamp"])//3600).rjust(4),"h", str(int(((task.fields["savedata"]["timestamp"]) % 3600) // 60)).rjust(2),"m", str(int((task.fields["savedata"]["timestamp"]) % 60)).rjust(2),"s"])
        savequeue = task.fields["savedata"]["savequeue"]
        # return Text(f"Saves/S: [gold]{persecond}[white] behind: [gold]{behind}[white] Savequeue: [gold]{savequeue:>3}[white] Mostrecentmatchid: [gold]{task.fields["savedata"]["lastmatchid"]:>3}[white]")
        # return Text("woag")
        return Text.from_markup(
        f"Saves/S:[gold1]{persecond}[/] "
        f"behind:[gold1]{behind}[/] "
        f"Savequeue:[gold1]{savequeue:>3}[/] "
        f"Mostrecentmatchid:[gold1]{task.fields["savedata"]["lastmatchid"]:>3}[/]",
        style="white",
)
class OrderedProgress(Progress):
    def get_renderables(self):
        rows = [copy(task) for task in self.tasks]
        total = sum(row.completed for row in rows)

        for row in rows:
            row.total = total
            # row.complete_style=(random.randint(1,200))

        rows.sort(key=lambda row: row.completed, reverse=True)
        yield self.make_tasks_table(rows)

tabledata = {"completed": 0, "democorrect": 0, "demoretry": 0, "demobad": 0}
progress = Progress(
    TextColumn("[progress.description]{task.description}"),
    TaskBarColumn(pulse_style="yellow", complete_style="cyan", finished_style="green"),
    MofNCompleteColumn("/", table_column=Column(justify="right")),
    TaskProgressColumn(justify="right"),
    TextColumn("{task.fields[moreinfo]}"),
)
savestats = Progress(    TextColumn("[progress.description]{task.description}"),Statsstuff())
progress.start()
tasks = {}
downloadertasks = {}
tasks["main"] = progress.add_task(
    "[red]batch progress", total=1000, start=False, complete_style="cyan",moreinfo =""
)
tasks["salted"] = progress.add_task("[red]demo urls", total=1000, start=False, complete_style="magenta",moreinfo="")
downloaderprogress = OrderedProgress(    TextColumn("[progress.description]{task.description}"),
    TaskBarColumn(pulse_style="yellow", complete_style="cyan", finished_style="green"),
    MofNCompleteColumn("/", table_column=Column(justify="right")),
    TaskProgressColumn(justify="right"), LastSeenColumn())
downloaderprogress.start()
statsbar = savestats.add_task("[pink]stats",savedata = {})
savestats.start()
@on("loadinggames")
def loadinggames():
    # with lock:
        progress.reset(tasks["main"], start=False, visible=True,description= "[pink]pulling matchids",total=1)
        progress.reset(tasks["salted"], start=False, visible=True,total=1,moreinfo = "")
@on("loadinggamesdone")
def loadinggames(queuesize,newtasks):
    # with lock:
        progress.start_task(tasks["main"])
        progress.start_task(tasks["salted"])
        progress.update(tasks["main"],total=queuesize,description = newtasks and "[green]new demos" or "[red]broken demos")
        progress.update(tasks["salted"],total=queuesize)
        tabledata["total"] = queuesize
@on("gamerequested")
def gamerequested(index, demourl):
    # with lock:
        progress.update(tasks["main"], completed=index + 1, )

@on("salted")
def salted(sucses):
    with lock:
        tabledata["democorrect"] += int(sucses is True)
        tabledata["demoretry"] += int(sucses is None)
        tabledata["demobad"] += int(sucses is False)
        progress.update(tasks["salted"], advance=  1,moreinfo = f"[blue]{tabledata["democorrect"]} [yellow]{tabledata["demoretry"]} [red]{tabledata["demobad"]}" )
@on("savedgame")
def savedgame(match_id,timetosave,savequeue):
    tabledata.setdefault("savestatus",{"demos":[]})
    now = int(time.time())
    tabledata["savestatus"]["demos"] = list(itertools.dropwhile(lambda x: x < now - 120,[*tabledata["savestatus"]["demos"],now]))
    tabledata["savestatus"]["lastmatchid"] = match_id
    tabledata["savestatus"]["timestamp"] = timetosave
    tabledata["savestatus"]["savequeue"] = savequeue
    savestats.update(statsbar,savedata = tabledata["savestatus"])
@on("heardfrom")
def heardfrom(token):
    with lock:
        tabledata.setdefault(token,{"demos":[]})
        if token not in downloadertasks:
            downloadertasks[token] = downloaderprogress.add_task(
                f"[white]{token}", total=None, complete_style="cyan",lastseen=int(time.time()),demos=[]
            )
        downloaderprogress.update(downloadertasks[token],lastseen= int(time.time()))
@on("submitdemo")
def submitdemo(token,democount,savequeue):
    with lock:
        tabledata.setdefault(token,{"demos":[]})
        now = int(time.time())
        tabledata[token]["demos"] = list(itertools.dropwhile(lambda x: x < now - 120,[*tabledata[token]["demos"],*[now]*democount]))
        tabledata["completed"] += democount
        if token not in downloadertasks:
            downloadertasks[token] = downloaderprogress.add_task(
                f"[white]{token}", total=None,lastseen=int(time.time()), complete_style="cyan",demos=[]
            )
        downloaderprogress.update(
            downloadertasks[token],  advance=democount,demos=tabledata[token]["demos"])

@on("geturl")
def geturl(token,count):
    pass


def generate_table() -> Table:
    """Make a new table."""
    table = Table()
    table.add_column("ID")
    table.add_column("Value")
    table.add_column("Status")

    for row in range(random.randint(2, 6)):
        value = random.random() * 100
        table.add_row(
            f"{row}", f"{value:3.2f}", "[red]ERROR" if value < 50 else "[green]SUCCESS"
        )
    return table


# with Live(generate_table(), refresh_per_second=4) as live:
#     for _ in range(40):
#         time.sleep(0.04)
#         live.update(generate_table())


# docker compose up -d update && docker compose attach update; docker compose kill update
