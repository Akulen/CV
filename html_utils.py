def sectionHead(section):
    return f"""<table class="table cv">
  <thead>
    <tr>
      <th class="bar" scope="col"><div></div></th>
      <th class="table-heading" scope="col">{section}</th>
    </tr>
  </thead>
  <tbody>"""

def sectionEnd():
    return """  </tbody>
</table>
"""
