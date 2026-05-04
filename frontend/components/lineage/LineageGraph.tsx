"use client";

import { useEffect, useRef } from "react";
import * as d3 from "d3";
import { scoreColor } from "@/lib/utils";
import type { LineageGraph as Graph, LineageNode } from "@/types";

interface SimNode extends LineageNode, d3.SimulationNodeDatum {}
interface SimLink extends d3.SimulationLinkDatum<SimNode> {
  description: string;
}

const TYPE_SHAPE: Record<string, string> = {
  source: "#5b9bff", transform: "#c6f24e", output: "#ff9f43",
};

export function LineageGraph({ graph }: { graph: Graph }) {
  const ref = useRef<SVGSVGElement | null>(null);

  useEffect(() => {
    if (!ref.current || graph.nodes.length === 0) return;
    const width = ref.current.clientWidth || 800;
    const height = 460;

    const nodes: SimNode[] = graph.nodes.map((n) => ({ ...n }));
    const idToNode = new Map(nodes.map((n) => [n.id, n]));
    const links: SimLink[] = graph.edges
      .filter((e) => idToNode.has(e.source) && idToNode.has(e.target))
      .map((e) => ({
        source: idToNode.get(e.source)!,
        target: idToNode.get(e.target)!,
        description: e.description,
      }));

    const svg = d3.select(ref.current);
    svg.selectAll("*").remove();
    svg.attr("viewBox", `0 0 ${width} ${height}`);

    svg.append("defs").append("marker")
      .attr("id", "arrow").attr("viewBox", "0 -5 10 10").attr("refX", 26)
      .attr("refY", 0).attr("markerWidth", 7).attr("markerHeight", 7)
      .attr("orient", "auto")
      .append("path").attr("d", "M0,-5L10,0L0,5").attr("fill", "#2e3a4d");

    const sim = d3.forceSimulation<SimNode>(nodes)
      .force("link", d3.forceLink<SimNode, SimLink>(links).distance(150).strength(0.6))
      .force("charge", d3.forceManyBody().strength(-650))
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collide", d3.forceCollide(46));

    const link = svg.append("g").selectAll("line").data(links).join("line")
      .attr("stroke", "#2e3a4d").attr("stroke-width", 1.5)
      .attr("marker-end", "url(#arrow)");

    const linkLabel = svg.append("g").selectAll("text").data(links).join("text")
      .text((d) => d.description).attr("fill", "#8b97a8")
      .attr("font-size", 9).attr("font-family", "monospace").attr("text-anchor", "middle");

    const node = svg.append("g").selectAll<SVGGElement, SimNode>("g")
      .data(nodes).join("g").style("cursor", "grab")
      .call(
        d3.drag<SVGGElement, SimNode>()
          .on("start", (event, d) => {
            if (!event.active) sim.alphaTarget(0.3).restart();
            d.fx = d.x; d.fy = d.y;
          })
          .on("drag", (event, d) => { d.fx = event.x; d.fy = event.y; })
          .on("end", (event, d) => {
            if (!event.active) sim.alphaTarget(0);
            d.fx = null; d.fy = null;
          })
      );

    node.append("circle").attr("r", 22)
      .attr("fill", "#11161f")
      .attr("stroke", (d) =>
        d.datasource_id ? scoreColor(d.dq_score) : (TYPE_SHAPE[d.node_type] ?? "#8b97a8"))
      .attr("stroke-width", 2.5);

    // Incident badge
    node.filter((d) => d.open_incidents > 0).append("circle")
      .attr("r", 7).attr("cx", 16).attr("cy", -16).attr("fill", "#ff5b5b");
    node.filter((d) => d.open_incidents > 0).append("text")
      .text((d) => d.open_incidents).attr("x", 16).attr("y", -13)
      .attr("text-anchor", "middle").attr("fill", "#0a0e14")
      .attr("font-size", 9).attr("font-weight", 700);

    node.append("text").text((d) => d.dq_score !== null ? Math.round(d.dq_score) : "")
      .attr("text-anchor", "middle").attr("dy", 4)
      .attr("fill", "#f3f7fd").attr("font-size", 12).attr("font-weight", 700)
      .attr("font-family", "monospace");

    node.append("text").text((d) => d.label)
      .attr("text-anchor", "middle").attr("dy", 38)
      .attr("fill", "#aab6c6").attr("font-size", 11).attr("font-family", "monospace");

    sim.on("tick", () => {
      link
        .attr("x1", (d) => (d.source as SimNode).x!)
        .attr("y1", (d) => (d.source as SimNode).y!)
        .attr("x2", (d) => (d.target as SimNode).x!)
        .attr("y2", (d) => (d.target as SimNode).y!);
      linkLabel
        .attr("x", (d) => ((d.source as SimNode).x! + (d.target as SimNode).x!) / 2)
        .attr("y", (d) => ((d.source as SimNode).y! + (d.target as SimNode).y!) / 2 - 4);
      node.attr("transform", (d) => `translate(${d.x},${d.y})`);
    });

    return () => { sim.stop(); };
  }, [graph]);

  return <svg ref={ref} width="100%" height={460} className="overflow-visible" />;
}

// minor update 5479
