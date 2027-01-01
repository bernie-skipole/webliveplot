"""
This uses htpy to generate the pages html content"
"""


from markupsafe import Markup

from htpy import Renderable, body, head, html, title, div, meta, script, link, p, a, h3

async def index_component(plotlist, pagetitle="WebLivePlot") -> Renderable:
    "Create the index page"
    return html(lang="en")[     
            head[
             meta(charset="UTF-8"),
             meta(name="viewport", content="width=device-width, initial-scale=1.0"),
             title[pagetitle],
             script(src="static/htmx.min.js"),          # important - htmx is required
             script(src="static/sse.js"),               # important - the sse htmx extension is required
             link(rel="stylesheet", href="static/normalize.css", type="text/css"),
             link(rel="stylesheet", href="static/sakura.css", type="text/css")      # a simple css library is used, other css libraries could be used
                ],
            body[
              div(hx_ext="sse", sse_connect="check")[     
                div("#here", hx_get="getcharts", hx_trigger="sse:update", hx_target="#here")[charts_component(plotlist)]
                  ]
                ],
               ]

async def charts_component(plotlist) -> Renderable:
    "Generates the html/svg of the charts"
    if not plotlist:
        return div[p["No data yet: Waiting.."]]
    charts = []
    for plotstring in plotlist:
        charts.append(div[Markup(plotstring)])  # 'Markup' is required to flag the plotstring svg code should not be escaped 
    return div[charts]


async def notfoundpage(pagetitle, indexurl) -> Renderable:
    "Generates a 'not found' page with a link to the top page"
    return html(lang="en")[     
            head[
             meta(charset="UTF-8"),
             meta(name="viewport", content="width=device-width, initial-scale=1.0"),
             title[pagetitle]
                ],
            body[
             div(style="margin-top:2vh")[
               p[
                a(href=str(indexurl))["Back to HomePage"]
                ]
               ],
             div(style="margin-top:8vh")[
               h3["Sorry, the page you requested has not been found"]
               ]
             ]
            ]


