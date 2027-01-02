# Copyright (C) 2023 - 2026 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
# SPDX-License-Identifier: MIT
#
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

r"""
Integrating PyFluent with PyWorkbench
-------------------------------------

This example sets up and solves a three-dimensional turbulent fluid flow
and heat transfer problem in a mixing elbow, which is common in piping
systems in power plants and process industries. Predicting the flow field
and temperature field in the area of the mixing region is important to
designing the junction properly.
"""
#%%
# This example uses Pyfluent settings objects API's.
#
# Problem description:
#    A cold fluid at 20 deg C flows into the pipe through a large inlet. It then mixes
#    with a warmer fluid at 40 deg C that enters through a smaller inlet located at
#    the elbow. The pipe dimensions are in inches, and the fluid properties and
#    boundary conditions are given in SI units. Because the Reynolds number for the
#    flow at the larger inlet is ``50,800``, a turbulent flow model is required.

#%%
# Performed required imports
# Performing essential imports for Ansys Workbench, Fluent Pythonic Interface and for downloading examples data.

# sphinx_gallery_start_ignore
# sphinx_gallery_thumbnail_path = "_static/thumbnails/pyfluent-workflow.png"
# sphinx_gallery_end_ignore
import os
import pathlib

import ansys.fluent.core as pyfluent
from ansys.fluent.core import examples
from ansys.workbench.core import launch_workbench

#%%
# Launch PyWorkbench service and use the script directory as client directory.

workdir = pathlib.Path("__file__").parent
wb = launch_workbench(client_workdir=str(workdir.absolute()), show_gui=False, use_insecure_connection=True)

#%%
# Download the input file from Fluent example database and upload it to PyWorkbench server.

import_filename = examples.download_file("mixing_elbow.msh.h5", "pyfluent/mixing_elbow")
wb.upload_file(import_filename)

#%%
# Find the full path to the uploaded file on the PyWorkbench server, so that later we can
# tell PyFluent server (which runs on the same machine as PyWorkbench server) where to load it
wb_server_dir = wb.run_script_string("""import json
dir = GetServerWorkingDirectory()
wb_script_result = json.dumps(dir)""")
uploaded_file = os.path.join(wb_server_dir, os.path.basename(import_filename))

#%%
# Generate a "FLUENT" System using Workbench Scripting API and record the system name

sys_name = wb.run_script_string("""import json
system1 = GetTemplate(TemplateName="FLUENT").CreateSystem()
wb_script_result = json.dumps(system1.Name)""")

#%%
# Launch PyFluent using the recorded system name and connect to it

server_info_file = wb.start_fluent_server(system_name=sys_name)
fluent_session = pyfluent.connect_to_fluent(server_info_file_name=server_info_file)

#%%
# Import mesh and perform mesh check
# Import the mesh and perform a mesh check, which lists the minimum and maximum
# x, y, and z values from the mesh in the default SI units of meters. The mesh
# check also reports a number of other mesh features that are checked. Any errors
# in the mesh are reported. Ensure that the minimum volume is not negative because
# Fluent cannot begin a calculation when this is the case.

fluent_session.file.read_mesh(file_name=uploaded_file)
fluent_session.mesh.check()

#%%
# Set working units for mesh
# Set the working units for the mesh to inches. Because the default SI units are
# used for everything except length, you do not have to change any other units
# in this example. If you want working units for length to be other than inches
# (for example, millimeters), make the appropriate change.

fluent_session.settings.setup.general.units_settings.new_unit(quantity = 'length', units_name = 'in', scale_factor = 1., offset = 0.)

#%%
# Enable heat transfer by activating the energy equation.

fluent_session.settings.setup.models.energy.enabled.set_state(True)

#%%
# Create a material named ``"water-liquid"``.

fluent_session.settings.setup.materials.database.copy_by_name(type="fluid", name="water-liquid")

#%%
# Set up the cell zone conditions for the fluid zone (``elbow-fluid``). Set ``material``
# to ``"water-liquid"``.

fluent_session.settings.setup.cell_zone_conditions.fluid['elbow-fluid'].general.material.set_state("water-liquid")

#%%
# Set up the boundary conditions for the inlets, outlet, and walls for CFD
# analysis.
# - cold inlet (cold-inlet), Setting: Value:
# - Velocity Specification Method: Magnitude, Normal to Boundary
# - Velocity Magnitude: 0.4 [m/s]
# - Specification Method: Intensity and Hydraulic Diameter
# - Turbulent Intensity: 5 [%]
# - Hydraulic Diameter: 4 [inch]
# - Temperature: 293.15 [K]

cold_inlet = fluent_session.settings.setup.boundary_conditions.velocity_inlet["cold-inlet"]
cold_inlet.momentum.velocity_magnitude.value.set_state(0.4)
cold_inlet.turbulence.turbulence_specification.set_state("Intensity and Hydraulic Diameter")
cold_inlet.turbulence.turbulent_intensity.set_state(0.05)
cold_inlet.turbulence.hydraulic_diameter.set_state("4 [in]")
cold_inlet.thermal.temperature.value.set_state(293.15)

#%%
# - hot inlet (hot-inlet), Setting: Value:
# - Velocity Specification Method: Magnitude, Normal to Boundary
# - Velocity Magnitude: 1.2 [m/s]
# - Specification Method: Intensity and Hydraulic Diameter
# - Turbulent Intensity: 5 [%]
# - Hydraulic Diameter: 1 [inch]
# - Temperature: 313.15 [K]

hot_inlet = fluent_session.settings.setup.boundary_conditions.velocity_inlet["hot-inlet"]
hot_inlet.momentum.velocity_magnitude.value.set_state(1.2)
hot_inlet.turbulence.turbulence_specification.set_state("Intensity and Hydraulic Diameter")
hot_inlet.turbulence.turbulent_intensity.set_state(0.05)
hot_inlet.turbulence.hydraulic_diameter.set_state("1 [in]")
hot_inlet.thermal.temperature.value.set_state(313.15)

#%%
# - pressure outlet (outlet), Setting: Value:
# - Backflow Turbulent Intensity: 5 [%]
# - Backflow Turbulent Viscosity Ratio: 4

fluent_session.settings.setup.boundary_conditions.pressure_outlet["outlet"].turbulence.backflow_turbulent_viscosity_ratio.set_state(4)

#%%
# Initialize flow field

fluent_session.solution.initialization.hybrid_initialize()

#%%
# Solve for 100 iterations
# Setting iteration count to 100 to solve the model.

fluent_session.settings.solution.run_calculation.parameters.iter_count.set_state(100)

#%%
# Update Solution using Workbench Journal Commands

script_string = """system1.GetComponent(Name="Solution").Update(AllDependencies=True)"""
wb.run_script_string(script_string)

#%%
# Postprocessing
# Create and display velocity vectors on the ``symmetry-xyplane`` plane.

#%%
# Configure graphics picture export
# Since Fluent is being run without the GUI, you must to export plots as picture files. Edit the picture settings to use a custom resolution so that the images are large enough.

graphics = fluent_session.settings.results.graphics
if graphics.picture.use_window_resolution.is_active():
    graphics.picture.use_window_resolution.set_state(False)
graphics.picture.x_resolution.set_state(1920)
graphics.picture.y_resolution.set_state(1440)

#%%
# Create and display velocity vectors on the ``symmetry-xyplane`` plane. Then, export the image for inspection.

graphics.vector["velocity_vector_symmetry"] = {}
velocity_symmetry = fluent_session.settings.results.graphics.vector["velocity_vector_symmetry"]
velocity_symmetry.print_state()
velocity_symmetry.field.set_state("velocity-magnitude")
velocity_symmetry.surfaces_list.set_state([
    "symmetry-xyplane",
])
velocity_symmetry.scale.scale_f.set_state(4)
velocity_symmetry.style.set_state("arrow")
velocity_symmetry.display()

graphics.views.restore_view(view_name="front")
graphics.views.auto_scale()
graphics.picture.save_picture(file_name="velocity_vector_symmetry.png")

#%%
# Compute the mass flow rate.

fluent_session.settings.solution.report_definitions.flux["mass_flow_rate"] = {}

mass_flow_rate = fluent_session.settings.solution.report_definitions.flux["mass_flow_rate"]
mass_flow_rate.boundaries.set_state([
    "cold-inlet",
    "hot-inlet",
    "outlet",
])
mass_flow_rate.print_state()
fluent_session.settings.solution.report_definitions.compute(report_defs=["mass_flow_rate"])

#%%
# Exit Fluent Session

wb.stop_fluent_server(system_name=sys_name)

#%%
# Copy exported Fluent image to PyWorkbench server working directory
# so that we can download it to the client side using PyWorkbench API;
# Alternatively, the image can be downloaded using PyFluent directly.

script = """import os, shutil, json
fs = GetFilesForContainer(GetSystem("FLU").GetContainer(ComponentName="Setup"))
image = os.path.join(os.path.dirname(fs[-1].Location), "velocity_vector_symmetry.png")
image_exists = os.path.exists(image)
if image_exists:
    shutil.copy(image, GetServerWorkingDirectory())
wb_script_result = json.dumps(image_exists)"""
has_image = wb.run_script_string(script)
if has_image:
    wb.download_file("velocity_vector_symmetry.png")

#%%
# Exit Workbench Session.

wb.exit()
