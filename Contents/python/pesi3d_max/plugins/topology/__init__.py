"""TopoGrid (until 1.3: Topology) - terrain from contour splines, from points
or from a site plan (PDF).

The terrain code and its dialog live in terrain.py (the former stand-alone
pesi_topology.py 1.0). The MacroScript names stay Topology_Contours /
Topology_Points / Topology_Edit, so existing hotkeys and toolbar buttons keep
working; the plugin id and folder stay «topology».
"""

NAME = "TopoGrid"


def _show_plan():
    from . import plan          # pypdf is loaded only when it is needed
    plan.show_plan()


def setup(app):
    from . import terrain

    app.add_action("contours", "Contours to Terrain…", terrain.show_contours,
                   tooltip="TopoGrid — terrain from the selected contour splines",
                   macro="Topology_Contours", icon="PESI3D\\Topology_Contours")
    app.add_action("points", "Points to Terrain…", terrain.show_points,
                   tooltip="TopoGrid — terrain through Point helpers, mesh vertices or spline knots",
                   macro="Topology_Points", icon="PESI3D\\Topology_Points")
    app.add_action("plan", "Site Plan to Terrain…", _show_plan,
                   tooltip="TopoGrid — spot heights read from a site plan (PDF)",
                   macro="Topology_Plan", icon="PESI3D\\Topology_Plan")
    app.add_action("edit", "Edit Terrain…", terrain.show_edit,
                   tooltip="TopoGrid — change the selected terrain made by TopoGrid",
                   macro="Topology_Edit", icon="PESI3D\\Topology_Edit")
