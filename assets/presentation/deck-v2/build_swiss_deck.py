#!/usr/bin/env python3
"""Build the v2 Swiss-style presentation from the guizang-ppt-skill template.

The original deck-content.html / deck-content.py / DOCX / PDF / PPTX are
kept untouched. This script only writes files inside assets/presentation/deck-v2.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


BASE = Path(__file__).resolve().parent
PROJECT = BASE.parents[2]
SKILL = Path(
    r"C:\Users\MR\.dsh\profiles\desktop\node_modules\dsh-guizang-design"
    r"\skills\guizang-ppt-skill"
)
TEMPLATE = SKILL / "assets" / "template-swiss.html"
TOTAL = 23


CSS = r"""
<style id="d056-swiss-edit">
/* Local typography: no Google Fonts / CDN is required at presentation time. */
:root{
  --font-display:'Bahnschrift','Microsoft YaHei','DengXian','Segoe UI',sans-serif;
  --font-sans:'Segoe UI','Microsoft YaHei','DengXian',sans-serif;
  --font-mono:'Cascadia Mono','Consolas','Microsoft YaHei',monospace;
  --sans-zh:'Microsoft YaHei','DengXian',sans-serif;
  --v2-alert:#ff5c00;
}
.canvas-card > .chrome-min{margin-bottom:min(2.9vh,28px);}
.canvas-card{padding-bottom:calc(4.4vh + 27px);}
.v2-kicker{
  display:flex;align-items:center;gap:.8vw;margin-bottom:1.5vh;
  font-family:var(--font-mono);font-size:min(.78vw,1.4vh);font-weight:600;
  line-height:1.2;letter-spacing:.13em;color:var(--accent-ink);
}
.v2-kicker::before{content:"";width:2.1vw;min-width:24px;height:2px;background:currentColor;}
.v2-title{
  max-width:1030px;margin:0;
  font-family:var(--font-display);font-size:min(3.42vw,5.85vh);
  font-weight:600;line-height:1.13;letter-spacing:-.035em;color:var(--text-primary);
}
.v2-lead{
  max-width:88ch;margin-top:3.7vh;
  font-size:min(1.32vw,2.25vh);line-height:1.55;color:var(--text-secondary);
}
.v2-body{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;padding-top:1.2vh;}
.v2-foot{
  flex:0 0 auto;display:flex;justify-content:space-between;align-items:flex-end;gap:2vw;
  margin-top:1.2vh;padding-top:1.2vh;border-top:1px solid var(--line);
  font-size:min(.82vw,1.42vh);line-height:1.5;color:var(--text-helper);
}
.v2-foot-note{max-width:82%;}
.v2-foot-meta{white-space:nowrap;font-family:var(--font-mono);letter-spacing:.04em;}
.v2-body h3{margin-bottom:1.72vh;}

/* 01 cover */
.v2-cover .canvas-card{background:var(--accent);color:var(--accent-on);}
.v2-cover-grid{flex:1;min-height:0;display:grid;grid-template-rows:auto 1fr auto;gap:2vh;}
.v2-cover-kicker{
  color:rgba(255,255,255,.72);font-family:var(--font-mono);font-size:min(.86vw,1.55vh);
  letter-spacing:.15em;text-transform:uppercase;line-height:1.4;
}
.v2-cover-title{
  align-self:center;margin:0;font-family:var(--font-display);
  font-size:min(10.4vw,17.1vh);font-weight:600;line-height:1.01;letter-spacing:-.06em;
  color:var(--accent-on);
}
.v2-cover-title-secondary{color:rgba(255,255,255,.88);font-weight:400;}
.v2-cover-bottom{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:end;gap:2vw;}
.v2-cover-lead{
  max-width:43ch;font-size:min(1.45vw,2.5vh);line-height:1.6;color:rgba(255,255,255,.82);
}
.v2-cover-byline{
  display:flex;flex-direction:column;align-items:flex-end;gap:.85vh;text-align:right;
  font-family:var(--font-mono);font-size:min(.75vw,1.35vh);line-height:1.5;
  letter-spacing:.06em;color:rgba(255,255,255,.68);
}
.v2-cover-route{color:rgba(255,255,255,.88);}

/* 02 agenda */
.v2-agenda{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:min(2vw,3.6vh);align-items:stretch;}
.v2-agenda-item{
  display:flex;flex-direction:column;gap:1vh;min-width:0;
  padding-top:1.8vh;border-top:2px solid var(--ink);
}
.v2-agenda-item:first-child{border-color:var(--accent);}
.v2-agenda-num{
  font-family:var(--font-mono);font-size:min(2.4vw,4.2vh);font-weight:400;
  line-height:1;letter-spacing:-.06em;color:var(--accent);
}
.v2-agenda-item:first-child .v2-agenda-num{color:var(--accent);}
.v2-agenda-kicker{font-family:var(--font-mono);font-size:min(.82vw,1.45vh);letter-spacing:.1em;color:var(--text-helper);}
.v2-agenda-item h3{font-size:min(1.62vw,2.82vh);font-weight:600;line-height:1.22;letter-spacing:-.025em;}
.v2-agenda-item p{font-size:min(1.02vw,1.82vh);line-height:1.58;color:var(--text-secondary);}

/* 03 statement */
.v2-statement-wrap{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;}
.v2-statement-mark{
  font-family:var(--font-mono);font-size:min(.85vw,1.5vh);color:var(--accent-ink);
  letter-spacing:.16em;margin-bottom:2.7vh;
}
.v2-statement-title{
  max-width:1240px;margin:0;font-family:var(--font-display);
  font-size:min(6.55vw,11.05vh);font-weight:600;line-height:1.12;letter-spacing:-.055em;
}
.v2-statement-sub{
  max-width:70ch;margin-top:3.7vh;font-size:min(1.42vw,2.52vh);line-height:1.65;
  color:var(--text-secondary);
}

/* 04 evidence ledger */
.v2-stats{
  display:grid;grid-template-columns:1.1fr repeat(4,1fr);
  border-top:2px solid var(--ink);border-bottom:1px solid var(--line);
}
.v2-stat{padding:1.9vh 1.35vw 1.7vh;border-left:1px solid var(--line);min-width:0;}
.v2-stat:first-child{border-left:0;padding-left:0;}
.v2-stat-num{
  display:block;font-family:var(--font-mono);font-size:min(4.35vw,7.65vh);
  font-weight:400;line-height:1;letter-spacing:-.075em;white-space:nowrap;
}
.v2-stat:first-child .v2-stat-num{font-size:min(5.15vw,9.1vh);color:var(--accent);}
.v2-stat-label{display:block;margin-top:1vh;font-size:min(1.01vw,1.8vh);line-height:1.4;color:var(--text-secondary);}
.v2-four-up{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:min(1.7vw,2.5vh);margin-top:2.6vh;}
.v2-insight{border-left:2px solid var(--line-strong);padding-left:1.15vw;min-width:0;}
.v2-insight strong{display:block;font-size:min(1.48vw,2.6vh);font-weight:600;line-height:1.25;letter-spacing:-.01em;}
.v2-insight span{display:block;margin-top:.8vh;font-size:min(.98vw,1.73vh);line-height:1.5;color:var(--text-secondary);}

/* 05 three missing pieces */
.v2-forces{display:grid;grid-template-columns:minmax(0,.87fr) minmax(0,1.3fr);gap:min(2.8vw,4.2vh);align-items:stretch;}
.v2-force-lead{
  display:flex;flex-direction:column;justify-content:space-between;gap:2.3vh;
  min-height:min(29vw,51vh);padding:min(2.6vw,1.7vh) min(2.2vw,1.8vh);
  background:var(--accent);color:var(--accent-on);
}
.v2-force-mark{font-family:var(--font-mono);font-size:min(.8vw,1.42vh);letter-spacing:.13em;color:rgba(255,255,255,.68);}
.v2-force-big{font-family:var(--font-display);font-size:min(3.35vw,5.6vh);font-weight:500;line-height:1.22;letter-spacing:-.035em;}
.v2-force-lead p{font-size:min(1.13vw,1.95vh);line-height:1.62;color:rgba(255,255,255,.78);}
.v2-force-list{display:flex;flex-direction:column;border-top:2px solid var(--ink);}
.v2-force-item{
  display:grid;grid-template-columns:auto 1fr;gap:min(1.6vw,2.7vh);
  align-items:start;padding:1.75vh 0;border-bottom:1px solid var(--line);
}
.v2-force-item:last-child{border-bottom:0;}
.v2-force-index{font-family:var(--font-mono);font-size:min(1vw,1.72vh);color:var(--accent);padding-top:.55vh;}
.v2-force-item h3{font-size:min(1.7vw,2.95vh);font-weight:600;line-height:1.2;letter-spacing:-.02em;}
.v2-force-item p{font-size:min(1.07vw,1.86vh);line-height:1.56;color:var(--text-secondary);}

/* 06 three actions */
.v2-three{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:min(1.7vw,2.8vh);}
.v2-subcard{
  display:flex;flex-direction:column;gap:1.1vh;min-height:min(28vw,50vh);
  padding:min(2.2vw,1.7vh) min(1.7vw,1.4vh);
  background:var(--grey-1);color:var(--ink);min-width:0;
}
.v2-subcard.primary{background:var(--accent);color:var(--accent-on);}
.v2-subcard .id{font-family:var(--font-mono);font-size:min(1.03vw,1.82vh);color:var(--accent);letter-spacing:.11em;}
.v2-subcard.primary .id{color:rgba(255,255,255,.65);}
.v2-subcard h3{font-size:min(3.05vw,5.25vh);font-weight:600;line-height:1.07;letter-spacing:-.045em;}
.v2-subcard .en{font-family:var(--font-mono);font-size:min(.76vw,1.35vh);letter-spacing:.12em;text-transform:uppercase;color:var(--text-helper);}
.v2-subcard.primary .en{color:rgba(255,255,255,.62);}
.v2-subcard p{font-size:min(1.15vw,2vh);line-height:1.56;color:var(--text-secondary);}
.v2-subcard.primary p{color:rgba(255,255,255,.82);}
.v2-subcard .end{margin-top:auto;padding-top:1.2vh;border-top:1px solid rgba(10,10,10,.17);font-size:min(.91vw,1.58vh);line-height:1.5;color:var(--text-helper);}
.v2-subcard.primary .end{border-color:rgba(255,255,255,.27);color:rgba(255,255,255,.72);}

/* 07 two input paths */
.v2-duo{display:grid;grid-template-columns:1fr 1fr;gap:min(2.1vw,3.2vh);align-items:stretch;}
.v2-duo-panel{
  display:flex;flex-direction:column;gap:1vh;min-height:min(30vw,52vh);min-width:0;
  padding:min(2.2vw,1.8vh) min(1.75vw,1.5vh);background:var(--grey-1);
}
.v2-duo-panel.accent{background:var(--accent);color:var(--accent-on);}
.v2-duo-label{font-family:var(--font-mono);font-size:min(.82vw,1.44vh);letter-spacing:.12em;color:var(--accent);}
.v2-duo-panel.accent .v2-duo-label{color:rgba(255,255,255,.68);}
.v2-duo-panel h3{font-size:min(2.05vw,3.54vh);font-weight:600;line-height:1.2;letter-spacing:-.035em;}
.v2-process{display:flex;flex-direction:column;gap:.8vh;margin-top:.4vh;}
.v2-process-step{display:grid;grid-template-columns:auto 1fr;gap:1vw;align-items:baseline;font-size:min(1.14vw,1.97vh);line-height:1.45;}
.v2-process-step b{font-family:var(--font-mono);font-weight:400;color:var(--accent);}
.v2-duo-panel.accent .v2-process-step b{color:rgba(255,255,255,.65);}
.v2-duo-note{margin-top:auto;padding-top:1.1vh;border-top:1px solid var(--line);font-size:min(.87vw,1.5vh);line-height:1.55;color:var(--text-helper);}
.v2-duo-panel.accent .v2-duo-note{border-color:rgba(255,255,255,.25);color:rgba(255,255,255,.72);}
.v2-shared-out{
  display:flex;align-items:center;gap:1vw;margin-top:1.5vh;
  font-family:var(--font-mono);font-size:min(.78vw,1.36vh);letter-spacing:.03em;color:var(--text-secondary);
}
.v2-shared-out::before,.v2-shared-out::after{content:"";height:1px;background:var(--line);flex:1;}

/* 08 five-step loop */
.v2-loop{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:1.1vw;}
.v2-loop-step{position:relative;min-width:0;padding-top:1.8vh;border-top:2px solid var(--line-strong);}
.v2-loop-step::before{content:"";position:absolute;left:0;top:-5px;width:10px;height:10px;background:var(--ink);}
.v2-loop-step:first-child::before{background:var(--accent);}
.v2-loop-step:not(:last-child)::after{
  content:"→";position:absolute;right:-.75vw;top:.65vh;
  font-family:var(--font-mono);font-size:min(1.1vw,1.95vh);color:var(--accent);
}
.v2-loop-step .step-no{font-family:var(--font-mono);font-size:min(2.1vw,3.8vh);line-height:1;color:var(--accent);letter-spacing:-.05em;}
.v2-loop-step h3{font-size:min(1.55vw,2.7vh);font-weight:600;line-height:1.25;letter-spacing:-.025em;}
.v2-loop-step p{font-size:min(1.03vw,1.8vh);line-height:1.55;color:var(--text-secondary);}
.v2-ribbon{
  display:flex;align-items:center;gap:1.2vw;margin-top:2.2vh;padding-top:1.3vh;border-top:1px solid var(--line);
  font-family:var(--font-mono);font-size:min(.8vw,1.4vh);line-height:1.5;color:var(--text-helper);
}
.v2-ribbon b{font-weight:400;color:var(--accent-ink);}
.v2-ribbon .spacer{flex:1;}

/* 09 capability grid */
.v2-cap-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:1.4vw;row-gap:2.1vh;}
.v2-cap{display:flex;flex-direction:column;gap:.55vh;min-width:0;padding-top:1.35vh;border-top:1px solid var(--ink);}
.v2-cap .no{font-family:var(--font-mono);font-size:min(.8vw,1.4vh);color:var(--accent);line-height:1.2;}
.v2-cap h3{font-size:min(1.4vw,2.46vh);font-weight:600;line-height:1.28;letter-spacing:-.018em;}
.v2-cap p{font-size:min(.99vw,1.75vh);line-height:1.5;color:var(--text-secondary);}

/* 10 + 14 product screenshots */
.v2-hero{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,.74fr);gap:min(2.4vw,3.4vh);align-items:center;height:100%;min-height:0;}
.v2-shot{min-width:0;}
.v2-shot-frame{border:1px solid var(--line);background:#fff;overflow:hidden;box-shadow:0 12px 32px rgba(10,10,10,.09);}
.v2-shot-frame img{display:block;width:100%;height:auto;}
.v2-shot-caption{padding-top:.75vh;font-size:min(.73vw,1.28vh);line-height:1.5;color:var(--text-helper);}
.v2-hero-stats{display:flex;flex-direction:column;border-top:2px solid var(--ink);padding-top:1.45vh;min-width:0;}
.v2-hero-stat{display:grid;grid-template-columns:auto 1fr;gap:1vw;align-items:baseline;padding:1.35vh 0;border-bottom:1px solid var(--line);}
.v2-hero-stat .num{font-family:var(--font-mono);font-size:min(3.45vw,6.05vh);line-height:1;letter-spacing:-.07em;color:var(--accent);}
.v2-hero-stat .label{font-size:min(.98vw,1.72vh);line-height:1.45;color:var(--text-secondary);}
.v2-hero-note{margin-top:1.4vh;font-size:min(.96vw,1.7vh);line-height:1.58;color:var(--text-secondary);}
.v2-hero .v2-shot{height:100%;min-height:0;display:flex;flex-direction:column;justify-content:center;}
.v2-hero .v2-shot-frame{flex:1 1 0;min-height:0;}
.v2-hero .v2-shot-frame img{height:100%;width:100%;object-fit:contain;object-position:center;}
.v2-hero .v2-shot-caption{flex:0 0 auto;}
.v2-shot-review{justify-content:center;}

/* 11 question-card detail */
.v2-card-visual{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:min(2.2vw,3.3vh);align-items:center;height:100%;min-height:0;}
.v2-card-shot{min-width:0;height:100%;min-height:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.v2-card-shot img{display:block;width:auto;height:auto;max-width:100%;max-height:100%;object-fit:contain;object-position:center;border:1px solid var(--line);}
.v2-detail-list{display:flex;flex-direction:column;border-top:2px solid var(--ink);min-width:0;}
.v2-detail{display:grid;grid-template-columns:auto 1fr;gap:1vw;align-items:baseline;padding:1.15vh 0;border-bottom:1px solid var(--line);}
.v2-detail:last-child{border-bottom:0;}
.v2-detail b{font-family:var(--font-mono);font-weight:400;font-size:min(.85vw,1.5vh);color:var(--accent);}
.v2-detail h3{font-size:min(1.26vw,2.2vh);font-weight:600;line-height:1.3;letter-spacing:-.012em;}
.v2-detail p{font-size:min(.96vw,1.68vh);line-height:1.5;color:var(--text-secondary);}

/* 12 data model */
.v2-model{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.15vw;}
.v2-entity{min-width:0;padding-top:1.6vh;border-top:2px solid var(--ink);}
.v2-entity .entity-key{font-family:var(--font-mono);font-size:min(.77vw,1.36vh);letter-spacing:.08em;color:var(--accent);}
.v2-entity h3{font-size:min(1.75vw,3.05vh);font-weight:600;line-height:1.2;letter-spacing:-.03em;}
.v2-entity p{font-size:min(1.02vw,1.8vh);line-height:1.55;color:var(--text-secondary);}
.v2-entity ul{list-style:none;margin-top:1vh;display:flex;flex-direction:column;gap:.45vh;}
.v2-entity li{position:relative;padding-left:1.15em;font-size:min(.95vw,1.67vh);line-height:1.44;color:var(--text-secondary);}
.v2-entity li::before{content:"·";position:absolute;left:.1em;color:var(--accent);font-weight:600;}
.v2-relation{
  display:flex;align-items:center;justify-content:space-between;gap:1.5vw;
  margin-top:2vh;padding-top:1.3vh;border-top:2px solid var(--ink);
  font-family:var(--font-mono);font-size:min(.85vw,1.5vh);line-height:1.55;color:var(--text-secondary);
}
.v2-relation strong{font-weight:400;color:var(--text-primary);}

/* 13 re-answer */
.v2-retake{display:grid;grid-template-columns:1fr auto 1fr;align-items:stretch;gap:1.4vw;}
.v2-retake-card{min-width:0;padding-top:1.65vh;border-top:2px solid var(--ink);}
.v2-retake-card.new{border-color:var(--accent);}
.v2-retake-card .label{font-family:var(--font-mono);font-size:min(.82vw,1.45vh);letter-spacing:.1em;color:var(--accent);}
.v2-retake-card h3{font-size:min(2.65vw,4.58vh);font-weight:600;line-height:1.12;letter-spacing:-.04em;}
.v2-retake-card p{font-size:min(1.15vw,1.97vh);line-height:1.6;color:var(--text-secondary);}
.v2-retake-arrow{display:flex;align-items:center;justify-content:center;width:4vw;font-family:var(--font-mono);font-size:min(2.2vw,3.9vh);color:var(--accent);}
.v2-compare-dims{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4vw;margin-top:2.3vh;padding-top:1.4vh;border-top:1px solid var(--line);}
.v2-compare-dim h3{font-size:min(1.35vw,2.4vh);font-weight:600;line-height:1.2;}
.v2-compare-dim p{font-size:min(.96vw,1.68vh);line-height:1.5;color:var(--text-secondary);}

/* 15 guardrails */
.v2-guards{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.3vw;}
.v2-guard{min-width:0;padding-top:1.65vh;border-top:2px solid var(--line-strong);display:flex;flex-direction:column;gap:.75vh;}
.v2-guard .no{font-family:var(--font-mono);font-size:min(.82vw,1.44vh);color:var(--accent);}
.v2-guard h3{font-size:min(1.56vw,2.7vh);font-weight:600;line-height:1.25;letter-spacing:-.022em;}
.v2-guard p{font-size:min(1vw,1.76vh);line-height:1.56;color:var(--text-secondary);}

/* 16 architecture */
.v2-arch{display:flex;flex-direction:column;gap:1.15vh;}
.v2-arch-row{display:grid;grid-template-columns:minmax(0,1.05fr) auto minmax(0,1.25fr) auto minmax(0,1fr);gap:.75vw;align-items:stretch;}
.v2-arch-box{min-width:0;padding:1.55vh 1.45vw;border:1px solid var(--line);background:#fff;}
.v2-arch-box.api{background:var(--accent);border-color:var(--accent);color:var(--accent-on);}
.v2-arch-box .tagline{font-family:var(--font-mono);font-size:min(.72vw,1.26vh);letter-spacing:.08em;line-height:1.35;color:var(--text-helper);}
.v2-arch-box.api .tagline{color:rgba(255,255,255,.65);}
.v2-arch-box h3{font-size:min(1.42vw,2.48vh);font-weight:600;line-height:1.25;letter-spacing:-.02em;}
.v2-arch-box p{font-size:min(.93vw,1.64vh);line-height:1.52;color:var(--text-secondary);}
.v2-arch-box.api p{color:rgba(255,255,255,.8);}
.v2-arch-arrow{display:flex;align-items:center;justify-content:center;font-family:var(--font-mono);font-size:min(1.72vw,3vh);color:var(--accent);}
.v2-arch-lower{display:grid;grid-template-columns:1.2fr 1fr;gap:1.3vw;}
.v2-arch-lower .v2-arch-box{display:flex;gap:1vw;align-items:baseline;}
.v2-arch-lower .v2-arch-box h3{flex:0 0 auto;}
.v2-arch-lower .v2-arch-box p{flex:1;}

/* 17 monolith */
.v2-why{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.35vw;}
.v2-why-item{min-width:0;padding-top:1.55vh;border-top:2px solid var(--ink);}
.v2-why-item .big{font-family:var(--font-mono);font-size:min(4.8vw,8.4vh);font-weight:400;line-height:1;letter-spacing:-.08em;color:var(--accent);}
.v2-why-item h3{font-size:min(1.6vw,2.8vh);font-weight:600;line-height:1.25;letter-spacing:-.025em;}
.v2-why-item p{font-size:min(1.04vw,1.82vh);line-height:1.58;color:var(--text-secondary);}

/* 18 cost and privacy ledger */
.v2-ledger{border-top:1px solid var(--line);}
.v2-ledger-row{display:grid;grid-template-columns:minmax(0,.75fr) minmax(0,.8fr) minmax(0,1.55fr);gap:1.3vw;align-items:baseline;padding:1.05vh 0;border-bottom:1px solid var(--line);}
.v2-ledger-row .num{font-family:var(--font-mono);font-size:min(3.4vw,5.8vh);line-height:1;font-weight:500;letter-spacing:-.07em;color:var(--text-primary);}
.v2-ledger-row .label{font-size:min(1.1vw,1.92vh);font-weight:600;line-height:1.35;}
.v2-ledger-row .desc{font-size:min(.98vw,1.72vh);line-height:1.45;color:var(--text-secondary);}
.v2-private-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.4vw;margin-top:1.65vh;}
.v2-private{min-width:0;padding-left:1vw;border-left:2px solid var(--line-strong);}
.v2-private strong{display:block;font-family:var(--font-mono);font-size:min(.82vw,1.43vh);letter-spacing:.06em;color:var(--accent);}
.v2-private span{display:block;margin-top:.45vh;font-size:min(.9vw,1.58vh);line-height:1.45;color:var(--text-secondary);}

/* 19 verification KPIs */
.v2-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.2vw;border-top:2px solid var(--ink);padding-top:1.65vh;}
.v2-kpi{min-width:0;border-left:1px solid var(--line);padding-left:1.1vw;}
.v2-kpi:first-child{border-left:0;padding-left:0;}
.v2-kpi .num{display:block;font-family:var(--font-mono);font-size:min(5.2vw,9.1vh);font-weight:400;line-height:1;letter-spacing:-.08em;color:var(--ink);}
.v2-kpi:first-child .num{color:var(--accent);}
.v2-kpi .name{display:block;margin-top:1.2vh;font-size:min(1.15vw,1.97vh);font-weight:600;line-height:1.35;}
.v2-kpi .note{display:block;margin-top:.55vh;font-size:min(.86vw,1.5vh);line-height:1.45;color:var(--text-secondary);}
.v2-check-list{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1.5vw;margin-top:2.2vh;padding-top:1.55vh;border-top:1px solid var(--line);}
.v2-check{font-size:min(.91vw,1.6vh);line-height:1.5;color:var(--text-secondary);}
.v2-check b{display:block;font-family:var(--font-mono);font-weight:600;color:var(--text-primary);}

/* 20 boundaries */
.v2-bounds{display:grid;grid-template-columns:1fr 1fr;gap:min(2.6vw,4vh);}
.v2-bound{min-width:0;padding-top:1.65vh;border-top:2px solid var(--accent);}
.v2-bound.open{border-color:var(--v2-alert);}
.v2-bound-label{font-family:var(--font-mono);font-size:min(.82vw,1.44vh);letter-spacing:.1em;color:var(--accent);}
.v2-bound.open .v2-bound-label{color:#a33b00;}
.v2-bound h3{font-size:min(1.85vw,3.2vh);font-weight:600;line-height:1.2;letter-spacing:-.03em;}
.v2-bound-list{list-style:none;margin-top:.65vh;}
.v2-bound-list li{position:relative;padding:.55vh 0 .55vh 1.25em;border-bottom:1px solid var(--line);font-size:min(.98vw,1.75vh);line-height:1.46;color:var(--text-secondary);}
.v2-bound-list li::before{content:"+";position:absolute;left:0;font-family:var(--font-mono);color:var(--accent);}
.v2-bound.open .v2-bound-list li::before{content:"!";color:#a33b00;}

/* 21 timeline */
.v2-time-list{display:flex;flex-direction:column;border-top:2px solid var(--ink);}
.v2-time-row{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,3fr);gap:1.5vw;align-items:start;padding:1.1vh 0;border-bottom:1px solid var(--line);}
.v2-time-date{font-family:var(--font-mono);font-size:min(1.24vw,2.16vh);line-height:1.35;font-weight:500;color:var(--accent);letter-spacing:.02em;}
.v2-time-copy h3{font-size:min(1.33vw,2.32vh);font-weight:600;line-height:1.3;letter-spacing:-.015em;}
.v2-time-copy p{font-size:min(.96vw,1.68vh);line-height:1.5;color:var(--text-secondary);}

/* 22 AI / human responsibility */
.v2-roles{display:grid;grid-template-columns:1fr 1fr;gap:min(2.2vw,3.5vh);}
.v2-role{min-width:0;padding:min(2vw,1.45vh) min(1.75vw,1.25vh);background:var(--grey-1);}
.v2-role.human{background:var(--accent);color:var(--accent-on);}
.v2-role .role-label{font-family:var(--font-mono);font-size:min(.8vw,1.4vh);letter-spacing:.09em;color:var(--accent);}
.v2-role.human .role-label{color:rgba(255,255,255,.68);}
.v2-role h3{font-size:min(1.75vw,3vh);font-weight:600;line-height:1.2;letter-spacing:-.03em;}
.v2-role-list{list-style:none;margin-top:.55vh;}
.v2-role-list li{position:relative;margin-left:1em;padding:.45vh 0;font-size:min(1.02vw,1.8vh);line-height:1.52;border-bottom:1px solid rgba(10,10,10,.12);color:var(--text-secondary);}
.v2-role-list li::before{content:"—";position:absolute;left:-1em;color:var(--accent);}
.v2-role.human .v2-role-list li{border-color:rgba(255,255,255,.22);color:rgba(255,255,255,.86);}
.v2-role.human .v2-role-list li::before{color:rgba(255,255,255,.6);}
.v2-role-foot{margin-top:1.1vh;padding-top:1vh;border-top:1px solid var(--line);font-size:min(.85vw,1.5vh);line-height:1.55;color:var(--text-helper);}
.v2-role.human .v2-role-foot{border-color:rgba(255,255,255,.25);color:rgba(255,255,255,.74);}

/* 23 closing */
.v2-closing .canvas-card{background:var(--accent);color:var(--accent-on);}
.v2-closing .v2-foot{margin-top:0;border-top-color:rgba(255,255,255,.32);color:rgba(255,255,255,.72);}
.v2-closing-grid{flex:1;min-height:0;display:grid;grid-template-columns:minmax(0,1.12fr) minmax(0,1fr);gap:min(4vw,5vh);align-items:center;}
.v2-closing-copy{display:flex;flex-direction:column;align-items:flex-start;}
.v2-closing-mark{font-family:var(--font-mono);font-size:min(.83vw,1.46vh);letter-spacing:.16em;color:rgba(255,255,255,.66);margin-bottom:2.2vh;}
.v2-closing h2{max-width:780px;margin:0;font-family:var(--font-display);font-size:min(4.5vw,7.8vh);font-weight:600;line-height:1.1;letter-spacing:-.055em;color:var(--accent-on);}
.v2-closing-lead{max-width:45ch;margin-top:3.7vh;font-size:min(1.35vw,2.3vh);line-height:1.65;color:rgba(255,255,255,.8);}
.v2-closing .v2-close-sign{margin-top:2.2vh;font-family:var(--font-mono);font-size:min(.78vw,1.38vh);letter-spacing:.06em;color:rgba(255,255,255,.64);}
.v2-close-points{display:flex;flex-direction:column;border-top:1px solid rgba(255,255,255,.42);}
.v2-close-point{padding:1.45vh 0;border-bottom:1px solid rgba(255,255,255,.28);}
.v2-close-point .close-id{font-family:var(--font-mono);font-size:min(.78vw,1.4vh);color:rgba(255,255,255,.62);}
.v2-close-point h3{margin-bottom:1.72vh;font-size:min(1.48vw,2.57vh);font-weight:600;line-height:1.28;color:#fff;letter-spacing:-.02em;}
.v2-close-point p{font-size:min(.94vw,1.65vh);line-height:1.5;color:rgba(255,255,255,.78);}
.v2-close-thanks{font-family:var(--font-display);font-size:min(1.45vw,2.5vh);font-weight:500;letter-spacing:.02em;color:rgba(255,255,255,.86);}

/* Prefer readable Chinese line-breaking; leave template controls and notes alone. */
.v2-title,.v2-lead,.v2-statement-title,.v2-statement-sub,.v2-subcard h3,.v2-subcard p{text-wrap:pretty;}
@media (prefers-reduced-motion: reduce){
  #deck{transition:none;}
}
</style>
"""


def chrome(n: int, section: str) -> str:
    return (
        '<div class="chrome-min">'
        '<div class="l">答辩错题本 / 软件工程项目汇报</div>'
        f'<div class="r">{n:02d} / {TOTAL:02d} · {section}</div>'
        '</div>'
    )


def header(kicker: str, title: str, lead: str) -> str:
    return (
        f'<div class="v2-kicker">{kicker}</div>'
        f'<h1 class="v2-title">{title}</h1>'
        f'<p class="v2-lead">{lead}</p>'
    )


def footer(note: str, meta: str = "把问题留下来，把下一次讲清楚") -> str:
    return (
        '<div class="v2-foot">'
        f'<span class="v2-foot-note">{note}</span>'
        f'<span class="v2-foot-meta">{meta}</span>'
        '</div>'
    )


def section(sid: str, layout: str, n: int, tag: str, body: str, extra_class: str = "") -> str:
    cls = "slide" + (f" {extra_class}" if extra_class else "")
    return (
        f'<section class="{cls}" data-layout="{layout}" data-slide-id="{sid}">'
        f'<div class="canvas-card">{chrome(n, tag)}{body}</div></section>'
    )


def build_slides() -> list[str]:
    slides: list[str] = []

    # 01 Cover
    slides.append(
        '<section class="slide accent v2-cover" data-layout="SWISS-COVER-ASCII" '
        'data-slide-id="cover" data-animate="hero">'
        '<div class="canvas-card">'
        '<canvas class="ascii-bg" aria-hidden="true"></canvas>'
        '<div class="chrome-min">'
        '<div class="l">软件工程课程项目 / 项目汇报</div>'
        '<div class="r">2026.12.30 · 01 / 23</div></div>'
        '<div class="v2-cover-grid">'
        '<div class="v2-cover-kicker">INTERVIEW REFLECTION AI · v0.1.0</div>'
        '<h1 class="v2-cover-title">答辩<br><span class="v2-cover-title-secondary">错题本</span></h1>'
        '<div class="v2-cover-bottom">'
        '<p class="v2-cover-lead">一个把面试和答辩里的问题留下来，再陪你重新回答一次的复盘工具。</p>'
        '<div class="v2-cover-byline">'
        '<span>软件工程 · 课程两周 MVP</span>'
        '<span>GitHub：Interview-Reflection-AI / v0.1.0</span>'
        '<span class="v2-cover-route">← → 翻页 · N 打开讲稿</span>'
        '</div></div></div></div></section>'
    )

    # 02 Agenda
    items = [
        ("01", "WHY", "为什么做", "把被追问的瞬间留下来。", "从真实答辩样本出发，确定用户、场景和边界。"),
        ("02", "WHAT", "做成什么", "从导入，到复习。", "把原始记录变成问题卡，再变成一次更好的回答。"),
        ("03", "HOW", "怎么做", "每一层都有职责。", "Next.js、FastAPI、数据库和 AI 约束。"),
        ("04", "PROOF", "怎么证明", "拿出可复核的证据。", "测试、隔离环境、发布包，也说明还没验证什么。"),
    ]
    agenda = '<div class="v2-agenda">' + "".join(
        f'<div class="v2-agenda-item"><span class="v2-agenda-num">{no}</span>'
        f'<span class="v2-agenda-kicker">{en}</span><h3>{zh}</h3><p>{line}</p><p>{desc}</p></div>'
        for no, en, zh, line, desc in items
    ) + '</div>'
    slides.append(section(
        "roadmap", "S19", 2, "汇报顺序",
        header("汇报顺序", "先看清问题、方案、工程与证据", "四个部分各回答一个问题：为什么做、做成什么、怎么做、怎么证明。")
        + f'<div class="v2-body">{agenda}</div>'
        + footer("一次汇报只讲一条主线：真实答辩记录 → 可复习的问题卡 → 可验证的工程交付。")
    ))

    # 03 Statement
    slides.append(section(
        "problem-statement", "S03", 3, "用户问题",
        '<div class="v2-statement-wrap">'
        '<div class="v2-statement-mark">01 / 被问住之后</div>'
        '<h1 class="v2-statement-title">被问住的瞬间，<br>两天后只剩一句「没答好」。</h1>'
        '<p class="v2-statement-sub">复盘需要留下当时的问题、回答和追问。没有这些证据，下一次只能凭印象重写记忆。</p>'
        '</div>'
        + footer("面试复盘不是再写一篇总结；它要把下一次能说清楚的动作留下来。")
    ))

    # 04 Real sample
    stats = [
        ("54:49", "一段脱敏课程答辩记录"),
        ("约50", "条发言"),
        ("39", "个提问"),
        ("20", "个问题组"),
        ("19", "条追问"),
    ]
    stat_html = '<div class="v2-stats">' + "".join(
        f'<div class="v2-stat"><span class="v2-stat-num">{num}</span><span class="v2-stat-label">{label}</span></div>'
        for num, label in stats
    ) + '</div>'
    insights = [
        ("证据", "“你怎么证明它更快？”"),
        ("取舍", "“为什么不选另一个方案？”"),
        ("个人贡献", "“哪一部分是你做的？”"),
        ("边界", "“失败和异常怎么处理？”"),
    ]
    insight_html = '<div class="v2-four-up">' + "".join(
        f'<div class="v2-insight"><strong>{name}</strong><span>{sample}</span></div>' for name, sample in insights
    ) + '</div>'
    slides.append(section(
        "real-sample", "S20", 4, "真实样本",
        header(
            "真实样本",
            "一份 54 分 49 秒的答辩，拆出 20 个问题组",
            "我把一段脱敏后的课程答辩记录按发言顺序整理。问题反复落在证据、取舍、个人贡献和边界四类方向上。"
        )
        + f'<div class="v2-body">{stat_html}{insight_html}</div>'
        + footer("样本只保留统计摘要，不把原始个人答辩内容复制进产品或公开仓库。")
    ))

    # 05 Three missing pieces
    forces = [
        ("01", "原话记不清", "只剩“当时没答好”的印象，想不起自己具体怎么回答。"),
        ("02", "追问链断了", "问题被压成一问一答的摘要，看不出老师沿着哪条论证继续追问。"),
        ("03", "变化没留下", "重写一遍就覆盖旧版本，之后看不见自己到底补了什么。"),
    ]
    force_html = '<div class="v2-forces">' \
        '<div class="v2-force-lead">' \
        '<span class="v2-force-mark">WHY THE LOOP BREAKS</span>' \
        '<div class="v2-force-big">复盘没有<br>可回看的<br>证据</div>' \
        '<p>如果原话、追问和重答都没有留下，复盘只能靠印象重写。下一次遇到同一问题，也未必答得更清楚。</p>' \
        '</div><div class="v2-force-list">' + "".join(
            f'<div class="v2-force-item"><span class="v2-force-index">{no}</span>'
            f'<div><h3>{title}</h3><p>{desc}</p></div></div>' for no, title, desc in forces
        ) + '</div></div>'
    slides.append(section(
        "missing-evidence", "S13", 5, "问题",
        header(
            "问题",
            "复盘常停在原地，因为三样信息没有留下来",
            "用户缺的不是一份漂亮的总结，而是能回看、能修改、能比较的原始材料。"
        )
        + f'<div class="v2-body">{force_html}</div>'
        + footer("目标用户：正在准备保研、考研、求职或课程答辩的在校生与应届生。")
    ))

    # 06 Three actions
    cards = [
        ("01", "留下", "CAPTURE", "导入文字或音频，保留原始问答、说话人和来源。", "先有原话，再谈分析。"),
        ("02", "看清", "UNDERSTAND", "拆成问题组、主问题和追问，再标出薄弱点。", "把“没答好”变成具体问题。"),
        ("03", "练会", "REHEARSE", "文字重答、自评、待复习队列，安排下一次练习。", "下一次开口时有新答案。"),
    ]
    card_html = '<div class="v2-three">' + "".join(
        f'<div class="v2-subcard{" primary" if i == 0 else ""}">'
        f'<span class="id">{no}</span><h3>{zh}</h3><span class="en">{en}</span>'
        f'<p>{desc}</p><div class="end">{end}</div></div>'
        for i, (no, zh, en, desc, end) in enumerate(cards)
    ) + '</div>'
    slides.append(section(
        "three-actions", "S05", 6, "产品思路",
        header(
            "产品思路",
            "三个动作，组成一条可持续的复盘闭环",
            "产品不追求替你答得更漂亮；它负责把材料留下来，把练习安排清楚。"
        )
        + f'<div class="v2-body">{card_html}</div>'
        + footer("首版只围着“文字或音频复盘”展开，不做实时面试提示，也不生成隐藏式标准答案。")
    ))

    # 07 Two input paths
    left_steps = [
        ("01", "粘贴或整理问答文本"),
        ("02", "按说话人标签分段"),
        ("03", "结构化提取问题与追问"),
    ]
    right_steps = [
        ("01", "上传文件或浏览器录音"),
        ("02", "后台分段转写"),
        ("03", "编辑清洗稿并主动审核"),
        ("04", "点击“应用”才写入问题卡"),
    ]
    duo = '<div class="v2-duo">' \
        '<div class="v2-duo-panel"><span class="v2-duo-label">INPUT A / TEXT</span>' \
        '<h3>文字记录</h3><div class="v2-process">' + "".join(
            f'<div class="v2-process-step"><b>{no}</b><span>{text}</span></div>' for no, text in left_steps
        ) + '</div><div class="v2-duo-note">支持“用户 / AI 评审 / 教授 / 专家”等说话人标签。提取前还可以补一段背景信息。</div></div>' \
        '<div class="v2-duo-panel accent"><span class="v2-duo-label">INPUT B / AUDIO</span>' \
        '<h3>复盘音频</h3><div class="v2-process">' + "".join(
            f'<div class="v2-process-step"><b>{no}</b><span>{text}</span></div>' for no, text in right_steps
        ) + '</div><div class="v2-duo-note">转写是可编辑文本。AI 审核只生成草稿；只有用户点击“应用”后才进入正式数据。</div></div></div>'
    slides.append(section(
        "two-input-paths", "S08", 7, "输入",
        header(
            "输入",
            "两种输入，共用同一套数据结构",
            "文字可以直接提取；音频先转写，再经过一次用户确认。两条路最终都落到问题组、问题和追问。"
        )
        + f'<div class="v2-body">{duo}<div class="v2-shared-out">共同产物：问题组 / 问题 / 追问 / 来源 / 原回答</div></div>'
        + footer("默认不自动触发 AI 审核；转写和清洗稿保存在对应的音频记录下，随音频删除。")
    ))

    # 08 Five-step loop
    loop = [
        ("01", "导入", "留下原始问答和音频转写。"),
        ("02", "提取", "草稿写问题组、主问题与追问。"),
        ("03", "确认", "编辑或应用后，才成为正式卡片。"),
        ("04", "重答", "原答保留，新回答单独成版本。"),
        ("05", "复习", "进入待复习队列，记录掌握与跳过。"),
    ]
    loop_html = '<div class="v2-loop">' + "".join(
        f'<div class="v2-loop-step"><span class="step-no">{no}</span><h3>{title}</h3><p>{desc}</p></div>'
        for no, title, desc in loop
    ) + '</div>'
    slides.append(section(
        "seven-action-loop", "S14", 8, "完整闭环",
        header(
            "完整闭环",
            "一条记录，要走完五个学习动作",
            "每一步都有可见的产物，后一步才能接着走。问题卡不是终点，复习和下一轮重答才是。"
        )
        + f'<div class="v2-body">{loop_html}'
        '<div class="v2-ribbon"><b>产物</b><span>场次 → 问题组 → 问题卡 → 重答版本 → 复习任务与历史</span><span class="spacer"></span><b>再次复盘</b></div></div>'
        + footer("跨场次的高频主题与复习重点，只在这些记录之上汇总；不是能力评分。")
    ))

    # 09 Capabilities
    caps = [
        ("01", "文字 / 音频导入", "文字直接提取；音频分段转写，保留可编辑的清洗稿。"),
        ("02", "问题组与追问链", "主问题、追问和原回答分开保存，能沿追问继续回看。"),
        ("03", "AI 审核草稿", "清洗稿和问题组草稿先存；用户确认并应用后才写正式数据。"),
        ("04", "重答与自评", "每次重答独立版本；对照结论、证据和边界补充。"),
        ("05", "待复习与历史", "待复习、已掌握、跳过；保留复习操作历史。"),
        ("06", "跨场次汇总", "高频主题至少出现在两个场次；复习重点按未掌握和严重度排序。"),
    ]
    cap_html = '<div class="v2-cap-grid">' + "".join(
        f'<div class="v2-cap"><span class="no">{no}</span><h3>{title}</h3><p>{desc}</p></div>'
        for no, title, desc in caps
    ) + '</div>'
    slides.append(section(
        "capability-map", "S16", 9, "功能",
        header(
            "功能",
            "六项能力，对应流程里的六个节点",
            "阅读顺序很简单：从原始问答，到问题卡、重答、复习，再到跨场次的重复问题。"
        )
        + f'<div class="v2-body">{cap_html}</div>'
        + footer("问题类型、考察方向和严重度都可人工修改；主动 AI 诊断只补缺失的复习任务，不覆盖人工修改。")
    ))

    # 10 Home screenshot
    hero_stats = [("4", "待复习问题"), ("4", "本周已掌握"), ("7", "累计模型调用")]
    hero_html = '<div class="v2-hero"><div class="v2-shot">' \
        '<div class="v2-shot-frame"><img src="images/home.png" alt="答辩错题本首页：待复习、掌握和模型调用概览截图" data-image-slot="d056-home"></div>' \
        '<div class="v2-shot-caption">首页截图｜隔离环境的浏览器 E2E，数据为合成记录</div></div>' \
        '<aside class="v2-hero-stats">' + "".join(
            f'<div class="v2-hero-stat"><span class="num">{num}</span><span class="label">{label}</span></div>'
            for num, label in hero_stats
        ) + '<p class="v2-hero-note">首页先回答“今天练什么”，再把成本、调用和复习入口放在同一张工作台上。</p></aside></div>'
    slides.append(section(
        "home-screen", "S15", 10, "界面",
        header(
            "界面",
            "打开首页，先看见下一步要练什么",
            "首页把待复习问题、本周掌握和模型用量放在前面。截图里的数字来自隔离测试，不来自真实用户。"
        )
        + f'<div class="v2-body">{hero_html}</div>'
        + footer("开发环境默认 SQLite，容器验证使用 PostgreSQL；数据都保存在本机配置的数据库。")
    ))

    # 11 Question-card anatomy
    details = [
        ("01", "原回答", "保留当时的说法，并标出“已人工修改”。"),
        ("02", "追问链", "主问题、追问和来源放在同一处，不用在聊天记录里翻找。"),
        ("03", "类型 / 考察方向 / 严重度", "AI 可以建议，用户可以改；卡片会显示修改标记。"),
        ("04", "语音反思", "浏览器可以录音或上传音频；转写后仍可人工修改。"),
        ("05", "AI 审核草稿", "清洗稿与问题组草稿先以待确认状态出现，应用后才写问题卡。"),
    ]
    detail_html = '<div class="v2-detail-list">' + "".join(
        f'<div class="v2-detail"><b>{no}</b><div><h3>{title}</h3><p>{desc}</p></div></div>'
        for no, title, desc in details
    ) + '</div>'
    question_html = '<div class="v2-card-visual"><div class="v2-card-shot">' \
        '<img src="images/question-card.png" alt="问题卡与语音反思界面截图，显示主问题、追问、原回答和语音反思入口" data-image-slot="d056-question-card">' \
        '</div>' + detail_html + '</div>'
    slides.append(section(
        "question-card", "S15", 11, "问题卡",
        header(
            "问题卡",
            "一张问题卡，把当时的回答和追问放在一起",
            "卡片以问题为中心组织材料：原回答、追问、考察方向、反思和重答都能从这里回到原场次。"
        )
        + f'<div class="v2-body">{question_html}</div>'
        + footer("录音只用于当前问题的语音反思；复盘音频走另一条流程，保存在本机私有目录。")
    ))

    # 12 Data model
    entities = [
        ("01 / SESSION", "场次", "一次面试或答辩。", ["标题、时间、来源", "原始文本 / 音频记录", "状态与删除标记"]),
        ("02 / GROUP", "问题组", "围绕同一个问题的讨论集合。", ["标题、状态、优先级", "主问题与追问", "人工修改标记"]),
        ("03 / QUESTION", "问题", "可以单独练习的一张卡。", ["原回答与问题类型", "考察方向、严重度", "来源、反思、重答"]),
        ("04 / HISTORY", "记录", "每次复盘留下新的版本。", ["复习任务与修改历史", "重答版本与自评", "调用与导航路径"]),
    ]
    entity_html = '<div class="v2-model">' + "".join(
        f'<div class="v2-entity"><span class="entity-key">{key}</span><h3>{title}</h3><p>{desc}</p><ul>'
        + "".join(f'<li>{item}</li>' for item in items)
        + '</ul></div>' for key, title, desc, items in entities
    ) + '</div>'
    slides.append(section(
        "data-model", "S17", 12, "数据模型",
        header(
            "数据模型",
            "四个核心实体，让复盘能回看也能继续",
            "场次保存原始材料；问题组和问题组织学习内容；历史记录保留变化。"
        )
        + f'<div class="v2-body">{entity_html}'
        '<div class="v2-relation"><strong>场次 1 : N 问题组 · 问题组 1 : N 问题 · 问题 1 : N 记录</strong><span>追问也是一个问题，指向它的主问题。</span></div></div>'
        + footer("删除分两种：软删除可恢复；永久擦除会移除场次及其关联数据。")
    ))

    # 13 Re-answer
    slides.append(section(
        "reanswer-history", "S08", 13, "重答",
        header(
            "重答",
            "重答保留原答，对比才有依据",
            "用户重新写一遍，系统把每次回答存成单独版本；进步由自己对照证据来记录。"
        )
        + '<div class="v2-body"><div class="v2-retake">'
        '<div class="v2-retake-card"><span class="label">ORIGINAL / 原回答</span><h3>保留当时<br>说过的话</h3>'
        '<p>从哪里开始回答、举了什么例子、漏掉了哪条边界，都留在原版本里。</p></div>'
        '<div class="v2-retake-arrow">→</div>'
        '<div class="v2-retake-card new"><span class="label">REHEARSE / 新回答</span><h3>重新组织<br>一次答案</h3>'
        '<p>新回答独立保存。可以修改结论、补充证据、重写边界，也可以只补一句话。</p></div>'
        '</div><div class="v2-compare-dims">'
        '<div class="v2-compare-dim"><h3>结论</h3><p>这次先说什么？有没有把主张说完整？</p></div>'
        '<div class="v2-compare-dim"><h3>证据</h3><p>举了什么案例、数字或实现细节来支撑？</p></div>'
        '<div class="v2-compare-dim"><h3>边界</h3><p>有没有说明限制、取舍和失败时的处理？</p></div>'
        '</div></div>'
        + footer("没有 AI 打分。系统保存版本和展示对比，是否进步由用户自己记录。")
    ))

    # 14 Review center
    review_stats = [("4", "待复习问题"), ("4", "活跃场次"), ("3", "高频主题")]
    review_html = '<div class="v2-hero v2-shot-review"><div class="v2-shot">' \
        '<div class="v2-shot-frame"><img src="images/review-center.png" alt="复习中心：跨场次高频主题、复习重点和待复习队列截图" data-image-slot="d056-review"></div>' \
        '<div class="v2-shot-caption">复习中心｜只统计未删除的场次、问题组和问题</div></div>' \
        '<aside class="v2-hero-stats">' + "".join(
            f'<div class="v2-hero-stat"><span class="num">{num}</span><span class="label">{label}</span></div>'
            for num, label in review_stats
        ) + '<p class="v2-hero-note">高频主题展示重复出现的问题；复习重点按“未掌握”和“严重度”排序，表示学习优先级。</p></aside></div>'
    slides.append(section(
        "review-center", "S15", 14, "复习",
        header(
            "复习",
            "复习中心把需要练的问题排在前面",
            "跨场次看重复出现的主题；复习重点把未掌握的问题放在前面。这里显示的是学习优先级，不是 AI 能力评分。"
        )
        + f'<div class="v2-body">{review_html}</div>'
        + footer("高频主题要求至少出现在两个场次；同一题的重复标签只计一次。待复习与先跳过合为未掌握，已掌握不计。")
    ))

    # 15 Guardrails
    guards = [
        ("01", "手动触发", "导入、审核、诊断、复习重点刷新都需要用户点击。没有后台自动改数据。"),
        ("02", "结构化校验", "问题、引用字段和来源要对得上；不合法输出不会写成正式记录。"),
        ("03", "用户确认", "审核草稿可编辑；通过后仍需“应用草稿”才写入场次与问题卡。"),
        ("04", "失败可查", "记录任务、模型、token、耗时和估算费用；失败调用也会保留。"),
    ]
    guard_html = '<div class="v2-guards">' + "".join(
        f'<div class="v2-guard"><span class="no">{no}</span><h3>{title}</h3><p>{desc}</p></div>'
        for no, title, desc in guards
    ) + '</div>'
    slides.append(section(
        "ai-guardrails", "S13", 15, "AI 约束",
        header(
            "AI 约束",
            "模型输出先进入草稿区，正式数据要用户确认",
            "AI 可以拆分、清洗和生成候选草稿；不能绕过校验，也不能自动覆盖人工修改。"
        )
        + f'<div class="v2-body">{guard_html}</div>'
        + footer("默认 LLM_PROVIDER=mock 时，文字类任务走本地规则；复盘音频转写仍调用百炼 ASR，需要本地密钥。")
    ))

    # 16 Architecture
    arch = '<div class="v2-arch">' \
        '<div class="v2-arch-row">' \
        '<div class="v2-arch-box"><span class="tagline">CLIENT / 7 PAGES</span><h3>Next.js 16.4</h3><p>首页、新建、问题卡、反思、重答、复习与详情入口。</p></div>' \
        '<div class="v2-arch-arrow">→</div>' \
        '<div class="v2-arch-box api"><span class="tagline">API / SERVER</span><h3>FastAPI · Python 3.13</h3><p>接口校验、事务、状态机、配额与调用前估算。</p></div>' \
        '<div class="v2-arch-arrow">→</div>' \
        '<div class="v2-arch-box"><span class="tagline">MODEL / PROVIDER</span><h3>可替换的模型接入</h3><p>文字任务默认 Mock，可选百炼；复盘音频走 Qwen3-ASR-Flash。</p></div>' \
        '</div>' \
        '<div class="v2-arch-lower">' \
        '<div class="v2-arch-box"><span class="tagline">DATA</span><h3>SQLite / PostgreSQL</h3><p>SQLAlchemy 2 + Alembic，17 个迁移；两种数据库都实测。</p></div>' \
        '<div class="v2-arch-box"><span class="tagline">PRIVATE</span><h3>本机音频目录</h3><p>复盘音频按场次私有保存，不进入 JSON 导出或备份。</p></div>' \
        '</div></div>'
    slides.append(section(
        "system-architecture", "S17", 16, "架构",
        header(
            "架构",
            "浏览器、服务端、存储和模型，各有职责",
            "前端不直接接触密钥；模型通过服务端配置选择，业务规则集中在 API。"
        )
        + f'<div class="v2-body">{arch}</div>'
        + footer("开发测试默认 SQLite（隔离数据库），发布验证使用 Docker Compose 与 PostgreSQL 16 容器。")
    ))

    # 17 Monolith decision
    why = [
        ("01", "事务简单", "场次、问题组、重答和复习记录在一个数据库里。一次操作需要一起成功或一起回滚。"),
        ("02", "交付成本低", "离线包只需要 API、Web、PostgreSQL 三枚镜像，启动就是一条 Compose 命令。"),
        ("03", "有证据再加", "当前没有多团队并行、独立扩缩容或明确的队列瓶颈。先保留一个可测的系统。"),
    ]
    why_html = '<div class="v2-why">' + "".join(
        f'<div class="v2-why-item"><span class="big">{no}</span><h3>{title}</h3><p>{desc}</p></div>'
        for no, title, desc in why
    ) + '</div>'
    slides.append(section(
        "monolith-decision", "S05", 17, "技术取舍",
        header(
            "技术取舍",
            "现在用模块化单体，不引入微服务",
            "这是一个课程两周 MVP，关键是把数据一致性和交付成本控制住，不是把部署图做得更大。"
        )
        + f'<div class="v2-body">{why_html}</div>'
        + footer("已做的验证：隔离 PostgreSQL 下 20 并发、30 分钟混合负载、重启持久化，以及迁移失败后的事务回滚。")
    ))

    # 18 Budget and privacy
    ledger = [
        ("5 次", "单场调用上限", "一场最多调用五次模型，超过后拒绝新的调用。"),
        ("1 元", "单场估算费用上限", "按调用前估算校验；一次请求超限就不发起。"),
        ("20 元", "全库演示预算", "跨场次累计估算；到达上限后拒绝新的调用。"),
        ("0 次", "发布验证付费调用", "离线包验证全程没有调用真实 LLM 或付费 ASR。"),
    ]
    ledger_html = '<div class="v2-ledger">' + "".join(
        f'<div class="v2-ledger-row"><span class="num">{num}</span><span class="label">{label}</span><span class="desc">{desc}</span></div>'
        for num, label, desc in ledger
    ) + '</div>'
    private_html = '<div class="v2-private-grid">' \
        '<div class="v2-private"><strong>密钥</strong><span>只在本地 .env；不进仓库、日志或镜像。</span></div>' \
        '<div class="v2-private"><strong>复盘音频</strong><span>保存在本机私有目录；不进 JSON 导出或备份。</span></div>' \
        '<div class="v2-private"><strong>用户控制</strong><span>Markdown / JSON 可导出；整场永久擦除需要输入标题确认。</span></div>' \
        '</div>'
    slides.append(section(
        "cost-and-privacy", "S20", 18, "成本与隐私",
        header(
            "成本与隐私",
            "成本和隐私，都落在具体的限制上",
            "不把“以后可能会贵”留给供应商账单。调用前检查配额和估算费用，音频和密钥留在本地。"
        )
        + f'<div class="v2-body">{ledger_html}{private_html}</div>'
        + footer("显示的是调用前估算，不是供应商账单；失败的调用也计数，但不记估算费用。")
    ))

    # 19 Verification
    kpis = [
        ("160", "后端测试通过", "pytest，3 条非阻断警告"),
        ("27/27", "浏览器 E2E 通过", "隔离 SQLite / Mock / 本地 ASR stub"),
        ("17", "数据库迁移", "head f8c2d4e6a1b3"),
        ("3/3", "发布容器健康", "API / Web / PostgreSQL 16"),
    ]
    kpi_html = '<div class="v2-kpis">' + "".join(
        f'<div class="v2-kpi"><span class="num">{num}</span><span class="name">{name}</span><span class="note">{note}</span></div>'
        for num, name, note in kpis
    ) + '</div>'
    check_html = '<div class="v2-check-list">' \
        '<div class="v2-check"><b>ruff check backend</b>通过；ESLint 通过。</div>' \
        '<div class="v2-check"><b>离线包</b>解压后加载三枚镜像；清空容器与卷可重新启动，17 个迁移自动应用。</div>' \
        '<div class="v2-check"><b>发布包冒烟</b>Mock 导入生成 1 个问题组，场次进入 ready；重启后数据仍在。</div>' \
        '</div>'
    slides.append(section(
        "verification", "S20", 19, "验证",
        header(
            "验证",
            "把“能运行”拆成可以复核的数字",
            "测试、端到端流程和发布包分别验证。它们覆盖不同层，不能互相替代。"
        )
        + f'<div class="v2-body">{kpi_html}{check_html}</div>'
        + footer("口径：160 passed / ruff 通过（12-29）；E2E 27/27（12-28，隔离套件）。发布包冒烟未重跑容器内浏览器 E2E。")
    ))

    # 20 Boundaries
    verified = [
        "课程两周 MVP 九条验收：9/9 通过（D046）。",
        "离线包解压、校验、加载镜像、启动三容器并健康检查。",
        "空卷自动迁移 17 步；重启后场次与音频哨兵文件仍在。",
        "隔离 PostgreSQL 16：20 并发、30 分钟混合负载、迁移失败回滚。",
    ]
    unverified = [
        "真实 LLM 与 ASR 的语义质量、速度分布和成本偏差。",
        "多实例并发、长期运行、生产备份与监控。",
    ]
    board_html = '<div class="v2-bounds">' \
        '<div class="v2-bound"><span class="v2-bound-label">VERIFIED / 已验证</span><h3>能拿出来复核的</h3><ul class="v2-bound-list">' + "".join(f'<li>{x}</li>' for x in verified) + '</ul></div>' \
        '<div class="v2-bound open"><span class="v2-bound-label">OPEN / 边界</span><h3>还没有证明的</h3><ul class="v2-bound-list">' + "".join(f'<li>{x}</li>' for x in unverified) + '</ul></div></div>'
    slides.append(section(
        "verification-boundaries", "S08", 20, "边界",
        header(
            "边界",
            "已经验证的，和还没有验证的",
            "把通过项和边界分开写，答辩时才不会被追问打破。"
        )
        + f'<div class="v2-body">{board_html}</div>'
        + footer("课程 MVP 验收通过不等于生产级 SaaS；未验证项也是下一步的边界。")
    ))

    # 21 Timeline
    timeline = [
        ("2026.11.15", "立项：先确定事后复盘", "记录需求、范围与验收标准；把“实时面试辅助”排除在首版外。"),
        ("2026.12.24", "课程两周 MVP 9/9", "D046 逐条核对九条验收标准，演示视频和 Docker 链路已交付。"),
        ("2026.12.25", "隔离 PostgreSQL 验证", "20 并发、重启持久化、迁移失败回滚与 30 分钟混合负载。"),
        ("2026.12.29", "自测、许可与 v0.1.0", "160 tests、27/27 E2E；MIT、AI 使用说明与离线部署包公开发布。"),
    ]
    time_html = '<div class="v2-time-list">' + "".join(
        f'<div class="v2-time-row"><span class="v2-time-date">{date}</span><div class="v2-time-copy"><h3>{title}</h3><p>{desc}</p></div></div>'
        for date, title, desc in timeline
    ) + '</div>'
    slides.append(section(
        "project-timeline", "S02", 21, "交付过程",
        header(
            "交付过程",
            "从 11 月 15 日到 12 月 29 日，一条可追溯的交付线",
            "不是等到最后一天才“整体测试”：每个阶段都有可运行产物、测试和文档。"
        )
        + f'<div class="v2-body">{time_html}</div>'
        + footer("公开仓库：github.com/xqh300999/Interview-Reflection-AI；v0.1.0 同时提供 MIT 许可与离线部署包。")
    ))

    # 22 AI usage
    roles = '<div class="v2-roles">' \
        '<div class="v2-role"><span class="role-label">AI / ASSISTANCE</span><h3>AI 参与实现与草稿</h3><ul class="v2-role-list">' \
        '<li>主要使用 DeepSeek Harness 编程代理做需求梳理、方案草稿与代码实现。</li>' \
        '<li>测试与 E2E 脚本、文档初稿、PPT 版式与文字草稿。</li>' \
        '<li>演示视频旁白由本地 TTS 生成；不是真人录音。</li>' \
        '<li>使用的工具、素材来源和生成方式在 docs/16 留档。</li></ul>' \
        '<div class="v2-role-foot">AI 产出经过测试、人工检查与筛选后才进入交付。</div></div>' \
        '<div class="v2-role human"><span class="role-label">OWNER / RESPONSIBILITY</span><h3>项目负责人负责范围和验收</h3><ul class="v2-role-list">' \
        '<li>确定做什么、不做什么，以及验收标准和成本边界。</li>' \
        '<li>运行、查看界面与文档，决定哪一版可以发布。</li>' \
        '<li>决定是否公开仓库、是否调用真实模型与第三方服务。</li>' \
        '<li>对最终交付负责；不把 AI 草稿直接当作完成结果。</li></ul>' \
        '<div class="v2-role-foot">提交记录只对应 GitHub 账号，不能据此推定真实署名。</div></div></div>'
    slides.append(section(
        "ai-use", "S08", 22, "AI 使用说明",
        header(
            "AI 使用说明",
            "AI 参与实现，验收和责任由项目负责人承担",
            "对外需要说清楚谁做了什么，以及哪些内容经过人工审查。这里只写能核实的事实。"
        )
        + f'<div class="v2-body">{roles}</div>'
        + footer("完整说明见 docs/16-project-summary.md；协助者的姓名与分工由负责人按实际情况补充。")
    ))

    # 23 Closing
    slides.append(
        '<section class="slide accent v2-closing" data-layout="SWISS-CLOSING-ASCII" '
        'data-slide-id="closing" data-animate="split-statement">'
        '<div class="canvas-card">'
        '<canvas class="ascii-bg" aria-hidden="true"></canvas>'
        '<div class="chrome-min"><div class="l">答辩错题本 / v0.1.0</div>'
        '<div class="r">23 / 23 · 谢谢</div></div>'
        '<div class="v2-closing-grid">'
        '<div class="v2-closing-copy"><div class="v2-closing-mark">CLOSING / 2026.12.30</div>'
        '<h2>把没答好的问题，<br>留到下一次讲清楚。</h2>'
        '<p class="v2-closing-lead">我做完了课程 MVP 的一条完整闭环。下一步，是找更多真实使用者，观察它是否真的有用。</p>'
        '<div class="v2-close-sign">答辩错题本 · Interview Reflection AI · MIT</div></div>'
        '<div class="v2-close-points">'
        '<div class="v2-close-point"><span class="close-id">01 / TODAY</span><h3>v0.1.0 已经可以拿到</h3><p>公开仓库、MIT 许可、离线部署包、演示视频。</p></div>'
        '<div class="v2-close-point"><span class="close-id">02 / PROOF</span><h3>160 tests · 27/27 E2E</h3><p>9/9 条课程 MVP 验收；发布包三容器健康。</p></div>'
        '<div class="v2-close-point"><span class="close-id">03 / NEXT</span><h3>真实使用，再决定下一步</h3><p>真实模型效果、录音质量、长期运行与真实用户反馈。</p></div>'
        '<div class="v2-close-thanks">谢谢，欢迎提问。</div>'
        '</div></div>'
        '<div class="v2-foot"><span class="v2-foot-note">公开仓库 github.com/xqh300999/Interview-Reflection-AI · 工程文档、离线包与演示视频见 GitHub Releases</span>'
        '<span class="v2-foot-meta">答辩错题本 · 2026.12.30</span></div>'
        '</div></section>'
    )
    return slides


NOTES = [
    {
        "id": "cover", "title": "答辩错题本", "minutes": 0.7,
        "purpose": "让听众知道项目名称、定位和演示主线。",
        "talk": [
            "大家好，我的项目叫答辩错题本。它做的是事后复盘：把面试和答辩里被问住的问题留下来，整理成可以再次练习的问题卡。",
            "今天我会用四个部分讲清楚：为什么做、做成什么、怎么做、怎么证明。最后也会说明这份作品还没有解决哪些问题。",
            "这份汇报只用公开的脱敏材料和测试数据；每个数字会说明来自哪里，也会讲清楚还没有验证的部分。",
        ],
        "transition": "先从用户为什么会需要它说起。",
    },
    {
        "id": "roadmap", "title": "汇报顺序", "minutes": 0.8,
        "purpose": "交代四段结构和每段回答的问题。",
        "talk": [
            "第一部分回答为什么做：来自一份真实答辩记录的追问，而不是凭空设想。",
            "第二部分看产品闭环，第三部分看架构、数据、AI 约束和成本，最后一部分拿出测试和发布证据，同时交代未验证项。",
            "我会把已经验证的事实和还没验证的边界分开讲，避免把课程演示说成真实上线效果。",
        ],
        "transition": "先看那段让我确定这个问题的答辩记录。",
    },
    {
        "id": "problem-statement", "title": "被问住之后", "minutes": 1.4,
        "purpose": "让听众代入用户失去原始复盘材料的状态。",
        "talk": [
            "很多人都经历过：答辩的时候没答好，两天后想复盘，只记得“当时被问住了”。",
            "到底问了什么、自己原话怎么说的、老师沿着哪句继续追问，这些全部在记忆里糊掉了。",
            "没有原话和追问，下一次只能重新想一个答案，很难知道哪里真的补上了。",
        ],
        "transition": "所以我先去看了一份确实存在的答辩记录，看看问题究竟长什么样。",
    },
    {
        "id": "real-sample", "title": "一份真实的答辩记录", "minutes": 1.8,
        "purpose": "用统计摘要证明需求来自真实样本，而不是功能清单。",
        "talk": [
            "这是一段脱敏后的课程答辩记录，长度五十四分四十九秒，转成文字后约有五十条发言、三十九个提问，最后整理成二十个问题组，其中有十九条追问。",
            "我关注的不是老师问了哪门课，而是问题怎样往下追：先要证据，再问为什么没有选另一条路线，接着问个人到底做了哪一部分，最后问边界和异常。",
            "这四类反复出现，后来变成了问题卡里的考察方向和复习重点。样本原文没有复制进产品，只留下了汇总。",
        ],
        "transition": "如果这些信息只留在聊天记录里，复盘通常会断在哪？",
    },
    {
        "id": "missing-evidence", "title": "三样信息没有留下来", "minutes": 1.7,
        "purpose": "把用户痛点落到产品要保留的对象上。",
        "talk": [
            "第一个断点是原话记不清。只记得没答好，想不起具体回答，于是复盘变成重写印象。",
            "第二个断点是追问链断了。问题被压成摘要以后，看不出老师为什么继续问。第三个断点是变化没留下。重写覆盖旧答案，之后无法判断自己究竟补了什么。",
            "所以这个产品要保留的不是一句“已复盘”的标记，而是原话、追问、重答和复习记录。",
        ],
        "transition": "基于这些断点，我把产品收敛成三个动作。",
    },
    {
        "id": "three-actions", "title": "留下、看清、练会", "minutes": 1.6,
        "purpose": "用一个完整闭环解释产品是什么。",
        "talk": [
            "第一是留下：导入文字，或者上传一段复盘音频，保留原始问答和来源。第二是看清：把材料拆成问题组、主问题和追问，找出薄弱点。",
            "第三是练会：用文字重新回答，记录自评，再进入待复习队列。这里没有实时面试提示，也没有隐藏答案。",
            "首版的边界也很明确：服务的是准备保研、考研、求职或课程答辩的学生，先把文字和音频这一条路走通。",
        ],
        "transition": "下面看这两条输入具体怎么进入同一个流程。",
    },
    {
        "id": "two-input-paths", "title": "两种输入路径", "minutes": 1.7,
        "purpose": "说明文字和音频的差异，以及确认制如何落在流程里。",
        "talk": [
            "文字记录可以直接整理成问答，按用户、AI 评审、教授这样的说话人标签分段，再提取问题。",
            "复盘音频多一步：上传或浏览器录音，后台分段转写，用户得到一份可编辑的清洗稿。之后可以主动要求审核，审核通过也只是草稿，还要点击应用才会写入问题卡。",
            "两条路最后都落到场次、问题组、问题和追问。转写结果不会自动改正式数据。",
        ],
        "transition": "把输入放进完整流程看，就得到五个学习动作。",
    },
    {
        "id": "seven-action-loop", "title": "五个学习动作", "minutes": 1.8,
        "purpose": "讲清楚闭环每个阶段的产物。",
        "talk": [
            "一条记录先成为一次场次，再经过提取、确认，成为问题卡。问题卡上保存主问题和追问，还有来源和原回答。",
            "接下来是重答：原回答不丢，新回答作为另一个版本保存。最后进入待复习队列，记录已掌握、跳过和复习历史。",
            "所以每一步都有产物。高频主题和复习重点也只是在这些记录上做汇总，它们是学习优先级，不能当成能力评分。",
        ],
        "transition": "把这些动作展开，就是现在的六个功能模块。",
    },
    {
        "id": "capability-map", "title": "六个功能节点", "minutes": 1.5,
        "purpose": "用六宫格交代产品范围，以及人机修改权。",
        "talk": [
            "功能可以按流程分成三对：导入和问题组负责留下材料，审核草稿和重答负责让用户确认并练习，复习历史和跨场次汇总负责把学习继续下去。",
            "问题类型、考察方向、严重度都可以被人工纠正，页面会显示修改标记。主动 AI 诊断只补缺失的复习任务，不会覆盖你已经改过的内容。",
            "这些能力都围绕同一张问题卡：先保留材料，再形成更好的回答，最后留下可复习的记录。",
        ],
        "transition": "这些功能在真实页面里是什么样？先看首页。",
    },
    {
        "id": "home-screen", "title": "首页：先看今天练什么", "minutes": 1.4,
        "purpose": "用截图把功能落到日常入口。",
        "talk": [
            "这是隔离环境里的首页截图，数据都是测试时生成的。顶部三块数字先回答：有多少待复习、这周掌握了多少、最近的模型调用怎样。",
            "下面有跨场次模型调用总览，能看到成功和失败、输入输出 token、耗时和估算费用。它和全库预算是同一套账。",
            "首页最后把入口收在新建复盘和待复习问题上，打开以后先看到下一步动作，不用先研究系统。",
        ],
        "transition": "进入一场复盘，核心对象是一张问题卡。",
    },
    {
        "id": "question-card", "title": "问题卡", "minutes": 1.8,
        "purpose": "解释卡片上每个区域为什么存在。",
        "talk": [
            "这张截图里，主问题和追问都在卡片上，原回答和人工修改标记也没有丢。问题可以有多个，主问题下面还能有追问。",
            "下面是语音反思区：可以点开始录音，也可以上传文件，再说一段自己的反思。转写后可以补充、删改，保存前还是可编辑文本。",
            "这张图还显示了 AI 审核草稿：审核通过只是等待应用，只有点应用草稿到问题卡，才会把清洗稿和问题组写进去。",
        ],
        "transition": "要把这些事情长期保存，需要一组清楚的数据实体。",
    },
    {
        "id": "data-model", "title": "四个核心实体", "minutes": 1.5,
        "purpose": "说明系统存什么、关系和删除边界。",
        "talk": [
            "场次是原始材料，保存一次面试或答辩的标题、时间、来源、文本和音频记录。问题组把围绕同一主题的问题放在一起，问题才是可以单独练习的卡片。",
            "追问也是问题，它通过关联指向主问题。每个问题下面再有重答、反思、复习任务和操作历史，所以变化不会覆盖原回答。",
            "删除有软删除和永久擦除。永久擦除会把场次及其关联数据一起移除，这是一个需要确认的操作。",
        ],
        "transition": "复习里最重要的是重答。它怎样保留变化？",
    },
    {
        "id": "reanswer-history", "title": "重答保留原答", "minutes": 1.8,
        "purpose": "说明版本对比和自评，不夸大 AI 判断。",
        "talk": [
            "左边是原回答，右边是新回答。系统不会用新答案覆盖旧答案，而是把每次重答存成独立版本。",
            "对比时用户可以按三个维度看：结论有没有说完整、证据有没有补上、边界有没有讲清楚。这些维度来自真实答辩里反复出现的追问方向。",
            "这里没有 AI 打分。系统只保存版本和展示前后变化，是否进步由用户自己写进自评。",
        ],
        "transition": "练过之后，还需要一个地方决定下一次先练什么。",
    },
    {
        "id": "review-center", "title": "复习中心", "minutes": 1.9,
        "purpose": "解释跨场次聚合和待复习队列。",
        "talk": [
            "复习中心上半部分显示跨场次高频主题。比如证据核验在不同场次反复出现，就可以成为下一轮的重点。它至少要在两个场次出现才会被列出来。",
            "下半部分按未掌握和严重度排序复习重点。严重度四到五是高严重度，显示的是学习优先级，不是给能力打分。",
            "再往下可以筛选待复习任务，随机抽一道题开始重答。统计只包含未删除的场次、问题组和问题，同一题的重复标签只计一次。",
        ],
        "transition": "AI 参与得越多，边界就越要写清楚。",
    },
    {
        "id": "ai-guardrails", "title": "AI 约束", "minutes": 1.8,
        "purpose": "说明自动化的边界：手动触发、校验、确认和失败可查。",
        "talk": [
            "导入、审核、整场诊断、刷新复习重点都要由用户点按钮触发，没有后台自动改数据。",
            "模型输出要经过结构化校验，字段不对、引用对不上原文就不会写成记录。审核结果只是草稿，编辑后还需要再次审核，最后由用户点击应用。",
            "失败调用也会被记录，包括任务、模型、耗时、token 和估算费用。默认文字类模型是 Mock，但复盘音频的 ASR 会调用百炼，所以本地密钥要自己配置。",
        ],
        "transition": "这些约束放在哪个系统结构里？下面是三层架构。",
    },
    {
        "id": "system-architecture", "title": "系统架构", "minutes": 1.6,
        "purpose": "讲清楚客户端、API、模型和存储职责。",
        "talk": [
            "前端是 Next.js，一共七个页面入口：首页、新建、问题卡、反思、重答、复习中心和场次详情。它不直接拿 API Key。",
            "中间的 FastAPI 负责业务校验、事务、状态、配额和调用前估算。右侧是可替换的模型接入，文字任务默认 Mock，可选百炼，复盘音频走 Qwen3-ASR-Flash。",
            "数据层有两种：日常开发和测试用 SQLite，发布验证用 PostgreSQL 16。复盘音频单独放在本机私有目录，不进入 JSON 导出。",
        ],
        "transition": "为什么没有把它拆成微服务？这其实是一个有意的取舍。",
    },
    {
        "id": "monolith-decision", "title": "模块化单体", "minutes": 1.5,
        "purpose": "用三个原因解释单体选择，不贬低其他架构。",
        "talk": [
            "第一，场次、问题组、重答和复习记录在一个数据库里，事务简单，出问题时可以一起回滚。",
            "第二，交付成本低。离线部署包就是 API、Web、PostgreSQL 三枚镜像，启动是一条 Compose 命令。第三，没有证据表明现在需要多团队并行或独立扩缩容。",
            "如果以后真的出现容量或多团队边界，再从瓶颈处拆出去。现有压力验证覆盖了 20 并发和 30 分钟混合负载，不能拿它当生产容量结论。",
        ],
        "transition": "除了架构，还有两项需要硬约束：成本和隐私。",
    },
    {
        "id": "cost-and-privacy", "title": "成本与隐私", "minutes": 1.8,
        "purpose": "让听众看到配额、估算、密钥和音频不是口号。",
        "talk": [
            "一场最多五次模型调用，单场估算费用上限是一元，整个演示库预算是二十元。这些是在调用前检查的，超限的请求根本不会发出去。",
            "发布包验证里，真实付费调用是零次：没有配置真实密钥，文字类任务走 Mock，音频也没有上传。",
            "密钥放在本地 env 文件，不进仓库、日志或镜像。复盘音频保存在本机私有目录；用户可以导出 Markdown 和 JSON，但音频不在导出和备份里。永久擦除整场时需要输入标题确认。",
        ],
        "transition": "这些说完了，接下来是证据：到底测了什么？",
    },
    {
        "id": "verification", "title": "验证", "minutes": 1.8,
        "purpose": "把测试结果、E2E、迁移和容器健康分口径说清。",
        "talk": [
            "最后一次后端测试是 160 个通过、3 条非阻断警告，ruff 检查通过，前端 ESLint 也通过。",
            "浏览器 E2E 是 27 个场景全部通过，这个数字来自隔离 SQLite 环境、Mock 文字模型和本地 ASR stub，不是直接对发布包运行的。",
            "发布包单独做了冒烟：三容器健康，空卷执行 17 个迁移；Mock 导入生成 1 个问题组，场次进入 ready；重启后场次和测试文件仍在。数据库迁移链的最后一个是 f8c2d4e6a1b3。",
        ],
        "transition": "但是通过项不等于全部，下面看还没有验证的部分。",
    },
    {
        "id": "verification-boundaries", "title": "验证边界", "minutes": 1.6,
        "purpose": "诚实地列出已验证与未验证的内容。",
        "talk": [
            "左边是已经可以复核的：课程 MVP 九条标准全部通过；离线包能启动并保留数据；空卷迁移 17 步；隔离 PostgreSQL 下完成过并发、重启、迁移失败和负载验证。",
            "右边还没有证明：真实模型和 ASR 的语义质量、长期生产运行。容器内的浏览器 E2E 也没有在发布验证里重跑。",
            "所以我把它定义为课程 MVP 交付，不把它说成生产级 SaaS。未验证项也是后续工作的边界。",
        ],
        "transition": "回头看，这四周里哪些节点让项目一步步走到这里？",
    },
    {
        "id": "project-timeline", "title": "交付时间线", "minutes": 1.4,
        "purpose": "展示从立项到发布的阶段和可追溯证据。",
        "talk": [
            "十一月十五日立项时先确定做赛后复盘，不把实时指导放进首版。十二月二十四日逐条核对课程 MVP 的九条验收标准。",
            "第二天在隔离 PostgreSQL 环境里验证了并发、重启持久化和迁移失败。到十二月二十九日，最终测试 160 个通过，浏览器 E2E 27 个全部通过。",
            "同一天，仓库公开了 MIT 许可、AI 使用说明和离线部署包。今天这份瑞士版 PPT 是课程提交材料的重新排版，产品版本仍然是 v0.1.0。",
        ],
        "transition": "这份项目里，哪些工作是 AI 做的？哪些责任由我承担？",
    },
    {
        "id": "ai-use", "title": "AI 使用说明", "minutes": 2.0,
        "purpose": "如实说明 AI 协助范围和负责人责任，不虚构署名。",
        "talk": [
            "这个项目主要使用 DeepSeek Harness 编程代理协助实现：需求梳理、方案草稿、代码、测试、E2E 脚本和文档初稿都有参与。演示视频的旁白是本地 TTS 生成的，不是真人录音。",
            "我负责决定范围、验收标准、成本边界，也实际运行和查看界面，决定哪里可以发布。AI 产出经过测试和人工筛选，才进入交付。",
            "这里的说法只停留在能核实的事实：GitHub 提交记录只对应账号，不能据此推断真实署名。协助者的姓名和具体分工，需要由我按实际情况补充，所以我不虚构贡献比例。",
        ],
        "transition": "最后，用三句话收束今天的内容。",
    },
    {
        "id": "closing", "title": "结尾", "minutes": 1.0,
        "purpose": "总结完成度、质量和下一步。",
        "talk": [
            "今天讲的是一个能走完整闭环的课程 MVP：公开仓库、MIT 许可、离线部署包和演示视频都可以拿到。",
            "目前能证明的是 160 个后端测试、27 个 E2E 场景、九条验收和发布包的三容器健康。下一步不是继续堆功能，而是找真实用户，再验证模型效果、录音质量和长期运行。",
            "谢谢，欢迎提问。",
        ],
        "transition": "结束并进入提问。",
    },
]


def build() -> None:
    template = TEMPLATE.read_text(encoding="utf-8")
    slides = build_slides()
    if len(slides) != TOTAL:
        raise SystemExit(f"Expected {TOTAL} slides, got {len(slides)}")
    if len(NOTES) != TOTAL:
        raise SystemExit(f"Expected {TOTAL} notes, got {len(NOTES)}")

    # Offline: remove the Google font references and the lucide CDN tags.
    lines = []
    for line in template.splitlines():
        if any(marker in line for marker in (
            "fonts.googleapis.com",
            "fonts.gstatic.com",
            "data-gz-fonts=",
            "unpkg.com/lucide",
            "lucide.createIcons",
        )):
            continue
        lines.append(line)
    out = "\n".join(lines)

    out = out.replace(
        "<title>[必填] 替换为 PPT 标题 · Deck Title</title>",
        "<title>答辩错题本 · 软件工程项目汇报</title>",
    )
    out = out.replace(
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
        '<meta name="description" content="答辩错题本：软件工程课程两周 MVP 的瑞士版项目汇报，v0.1.0。">',
    )
    out = out.replace("</head>", CSS + "\n</head>", 1)

    new_deck = (
        '<div id="deck">\n'
        + "\n".join(slides)
        + '\n</div>\n<div id="nav"></div>'
    )
    out, count = re.subn(
        r'<div id="deck">.*?<div id="nav"></div>',
        lambda _m: new_deck,
        out,
        count=1,
        flags=re.S,
    )
    if count != 1:
        raise SystemExit("Could not replace the template deck region.")

    # Replace the sample SPEAKER_NOTES array with our 23 notes.
    notes_json = json.dumps(NOTES, ensure_ascii=False, indent=2)
    out, count = re.subn(
        r"const SPEAKER_NOTES\s*=\s*\[.*?\];",
        lambda _m: "const SPEAKER_NOTES = " + notes_json + ";",
        out,
        count=1,
        flags=re.S,
    )
    if count != 1:
        raise SystemExit("Could not replace SPEAKER_NOTES.")
    if "window.__SPEAKER_NOTES__" not in out:
        out = out.replace(
            "const SPEAKER_NOTES = " + notes_json + ";",
            "const SPEAKER_NOTES = " + notes_json + ";\nwindow.__SPEAKER_NOTES__ = SPEAKER_NOTES;",
            1,
        )

    # Use the local motion runtime only.
    out = out.replace(
        "https://cdn.jsdelivr.net/npm/guizang-design@latest/assets/motion.min.js",
        "./assets/motion.min.js",
    )

    (BASE / "index.html").write_text(out, encoding="utf-8")
    print(f"wrote {BASE / 'index.html'} ({len(out):,} chars, {len(slides)} slides)")
    print("notes minutes:", round(sum(float(n["minutes"]) for n in NOTES), 2))


if __name__ == "__main__":
    build()
