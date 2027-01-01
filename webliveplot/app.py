"""
This creates a starlette app, defining routes, and calling on module make_index
to generate the html.

On receiving an SSE request to 'check', it uses an asyncgenerator to send SSE events
back to the calling web browser requesting it updates its plots.

The browser does this by calling getcharts.

This action is generated on the browser via htmx

"""

import asyncio

from pathlib import Path

from asyncio.exceptions import TimeoutError

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
from starlette.responses import RedirectResponse

from htpy.starlette import HtpyResponse

from sse_starlette import EventSourceResponse

from .make_index import index_component, charts_component, notfoundpage


class CheckChange:
    """Iterate whenever a page update is requested."""

    def __init__(self, page):
        self.page = page

    def __aiter__(self):
        return self

    async def __anext__(self):
        """Whenever there is an update requested, return an event dictionary
           or send one every thirty seconds regardless"""
        while True:
            if self.page:
                try:
                    # note: this 30 seconds could be increased/decreased as required
                    await asyncio.wait_for(self.page.chart_event.wait(), timeout=30.0)
                except TimeoutError:
                    pass
            else:
                await asyncio.sleep(30)
            # a chart_event or a 30 seconds timeout has occurred
            return {"event":"update", "data":"update"}


async def check(request: Request) -> EventSourceResponse:
    "Called from the browser, using htmx, setting up the SSE stream"
    return EventSourceResponse(CheckChange(request.app.state.page))


async def getcharts(request: Request) -> HtpyResponse|RedirectResponse:
    "This updates the list of charts"
    if request.headers.get('hx-request'):
        page = request.app.state.page
        return HtpyResponse(charts_component(plotlist=page.plotlist))
    # not from htmx, so redirect to index page
    return RedirectResponse(url=request.url_for("index"))


async def index(request: Request) -> HtpyResponse:
    "The top index page"
    page = request.app.state.page
    return HtpyResponse(index_component(plotlist=page.plotlist, pagetitle=page.title))


async def notfound(request: Request, exc: HTTPException) -> HtpyResponse:
    "This is the not found page of the site"
    page = request.app.state.page
    # get the url for the 'index' route
    indexurl = request.url_for("index")
    return HtpyResponse(notfoundpage(pagetitle=page.title, indexurl=indexurl), status_code=exc.status_code)



def make_app(page):
    "Create the Starlette App, and set the page as an app.state attribute"

    # location of static files, for CSS and javascript
    staticfiles = Path(__file__).parent.resolve() / "static"

    exception_handlers = {
                          404: notfound
                         }

    app = Starlette(
        routes=[
            Route("/", index, name="index"),  # name given so index url can be found
            Route("/getcharts", getcharts),
            Route("/check", check),
            Mount('/static', app=StaticFiles(directory=staticfiles), name="static")
               ],
        exception_handlers=exception_handlers
        )

    app.state.page = page
    return app

