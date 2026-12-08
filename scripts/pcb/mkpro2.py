import json,sys
def cls(name, track, clear, prio):
    return {"name":name,"clearance":clear,"track_width":track,"via_diameter":0.6,"via_drill":0.3,
            "microvia_diameter":0.3,"microvia_drill":0.1,"diff_pair_width":0.2,"diff_pair_gap":0.25,
            "diff_pair_via_gap":0.25,"wire_width":6,"bus_width":12,"line_style":0,
            "pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","priority":prio}
n=sys.argv[1]; c=json.load(open(sys.argv[2]))
classes=[cls("Default",0.25,0.15,2147483647)]; pats=[]
for i,(cn,cc) in enumerate(c.get("classes",{}).items()):
    classes.append(cls(cn,cc["track"],cc["clear"],i))
    for net in cc["nets"]: pats.append({"netclass":cn,"pattern":net})
pro={"board":{"design_settings":{
      "defaults":{"board_outline_line_width":0.05,"copper_line_width":0.2,"copper_text_size_h":1.5,"copper_text_size_v":1.5,"copper_text_thickness":0.3,"silk_line_width":0.12,"silk_text_size_h":1.0,"silk_text_size_v":1.0,"silk_text_thickness":0.15},
      "rule_severities":{"lib_footprint_issues":"ignore","lib_footprint_mismatch":"ignore","silk_overlap":"warning","silk_over_copper":"warning","silk_edge_clearance":"warning","text_height":"warning","text_thickness":"warning","courtyards_overlap":"error","footprint_type_mismatch":"ignore","missing_courtyard":"ignore"},
      "rules":{"min_clearance":0.15,"min_connection":0.15,"min_track_width":0.15,"min_via_diameter":0.5,"min_via_annular_width":0.13,
               "min_through_hole_diameter":0.3,"min_hole_clearance":0.25,"min_hole_to_hole":0.25,"min_copper_edge_clearance":0.3,
               "min_silk_clearance":0.0,"min_text_height":0.8,"min_text_thickness":0.08,"solder_mask_to_copper_clearance":0.0,
               "min_microvia_diameter":0.2,"min_microvia_drill":0.1,"min_resolved_spokes":1,"use_height_for_length_calcs":True},
      "track_widths":[0.0,0.25,0.4,0.5],"via_dimensions":[{"diameter":0.0,"drill":0.0},{"diameter":0.6,"drill":0.3}],
      "zones_allow_external_fillets":False}},
     "net_settings":{"classes":classes,"meta":{"version":4},"netclass_patterns":pats},
     "meta":{"filename":n+".kicad_pro","version":3}}
json.dump(pro,open(sys.argv[3],"w"),indent=2)
print("pro ok")
