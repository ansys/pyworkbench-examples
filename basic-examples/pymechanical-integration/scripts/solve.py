# Copyright (C) 2023 - 2027 Synopsys, Inc. and ANSYS, Inc. All rights reserved.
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

# ruff: noqa

import json
import os

ExtAPI.Application.ScriptByName("jscript").CallJScript("doGraphicsFit")

analysis = Model.Analyses[0]

fixed_support = analysis.AddFixedSupport()
selection = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
selection.Ids = [19]
fixed_support.Location = selection

force = analysis.AddForce()
selection1 = ExtAPI.SelectionManager.CreateSelectionInfo(SelectionTypeEnum.GeometryEntities)
selection1.Ids = [13]
force.Location = selection1
force.Magnitude.Output.SetDiscreteValue(0, Quantity(800, "N"))

mesh = Model.Mesh
mesh.GenerateMesh()

solution = analysis.Solution
total_deformation = solution.AddTotalDeformation()

solution.Solve(True)

mechdir = analysis.Children[0].SolverFilesDirectory
export_path = os.path.join(mechdir, "deformation.png")
total_deformation.Activate()
Graphics.ExportImage(export_path, GraphicsImageExportFormat.PNG)

results = { "total_deformation": str(total_deformation.Maximum) }
json.dumps(results)
