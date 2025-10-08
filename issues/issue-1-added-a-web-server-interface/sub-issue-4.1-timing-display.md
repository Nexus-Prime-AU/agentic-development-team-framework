# Sub-Issue 4.1: Timing and Metrics Display

**Parent Issue:** #1 - Web Server Interface
**Phase:** 4 - Timing and Metrics
**Estimated Time:** 2 Claude hours
**Assigned To:** Fiona (UI/UX Developer)

## Description

Create expandable rows in the dashboard that show detailed timing breakdowns by agent and phase. Users should be able to click a project to expand and see how much real Claude time was spent on each part of the SDLC, helping them understand resource consumption and optimize future allocations.

## Technical requirements

**Expandable row interface:**
- Click project row to expand/collapse
- Show timing breakdown beneath main row
- Smooth expand/collapse animation
- Indicator icon (▶ collapsed, ▼ expanded)

**Timing breakdown sections:**

1. **Summary Stats**
   - Total elapsed time
   - Total turns used / allocated
   - Turn efficiency percentage
   - Status completion time (if complete)

2. **Agent Breakdown**
   - Table of all agents that worked
   - Time spent per agent (ms/s/m)
   - Percentage of total time
   - Number of tasks completed
   - Sort by time descending

3. **Phase Breakdown**
   - Table of SDLC phases
   - Time spent per phase
   - Percentage of total time
   - Primary agent for phase
   - Sort chronologically

4. **Turn Optimization**
   - For completed projects only
   - Allocated vs. Used comparison
   - Efficiency calculation: (Used / Allocated) × 100%
   - Recommendation for next time
   - Historical average if available

## UI specifications

**Expanded row layout:**
```
┌────────────────────────────────────────────────────────────────┐
│ ▼ my-project      [Complete]  Complete  180/200  42m 15s  ...│
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│   📊 Summary                                                   │
│   Total Time: 42m 15s    Turns: 180 / 200 (90%)               │
│   Efficiency: Excellent - under budget by 20 turns             │
│                                                                 │
│   👤 Time by Agent                                             │
│   ┌──────────────────────────────────────────────────────┐    │
│   │ Agent      │ Time     │ % of Total │ Tasks │          │    │
│   ├──────────────────────────────────────────────────────┤    │
│   │ Developer  │ 25m 30s  │    60%     │   8   │ ▓▓▓▓▓▓  │    │
│   │ Cowboy     │  8m 15s  │    20%     │   3   │ ▓▓      │    │
│   │ Tanya      │  5m 10s  │    12%     │   1   │ ▓       │    │
│   │ Colin      │  3m 20s  │     8%     │   1   │ ▓       │    │
│   └──────────────────────────────────────────────────────┘    │
│                                                                 │
│   🔄 Time by Phase                                             │
│   ┌──────────────────────────────────────────────────────┐    │
│   │ Phase        │ Time     │ % of Total │ Agent │        │    │
│   ├──────────────────────────────────────────────────────┤    │
│   │ Development  │ 25m 30s  │    60%     │ Dev   │ ▓▓▓▓▓▓ │    │
│   │ Planning     │  8m 15s  │    20%     │ Cowboy│ ▓▓     │    │
│   │ Requirements │  5m 10s  │    12%     │ Tanya │ ▓      │    │
│   │ Review       │  3m 20s  │     8%     │ Colin │ ▓      │    │
│   └──────────────────────────────────────────────────────┘    │
│                                                                 │
│   💡 Turn Optimization                                         │
│   You allocated 200 turns but only used 180 (90%)             │
│   ✅ Recommendation: Allocate 190 turns next time             │
│   📈 Avg efficiency across 5 projects: 88%                    │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

**Efficiency indicators:**
```
< 50%:  ⚠️  Over-allocated (wasted resources)
50-70%: ℹ️  Good (some buffer remaining)
70-90%: ✅ Excellent (well optimized)
90-100%: ⚠️  Tight (consider more buffer)
> 100%: ❌ Under-allocated (needed more turns)
```

**Time formatting:**
- Milliseconds: "123ms" (< 1s)
- Seconds: "45s" (< 1m)
- Minutes: "5m 30s" (< 1h)
- Hours: "1h 15m 30s" (>= 1h)

**Percentage bar:**
- Visual bar representing percentage
- Color: Blue gradient
- Width proportional to percentage
- Label shows exact percentage

## JavaScript implementation

```javascript
class TimingDisplay {
  constructor(projectId) {
    this.projectId = projectId;
    this.expanded = false;
    this.timingData = null;
  }

  async toggle() {
    this.expanded = !this.expanded;

    if (this.expanded) {
      await this.loadTimingData();
      this.render();
    } else {
      this.hide();
    }
  }

  async loadTimingData() {
    const response = await fetch(`/api/projects/${this.projectId}/timing`);
    this.timingData = await response.json();
  }

  render() {
    const container = this.getExpandedRowContainer();

    const html = `
      <div class="timing-breakdown">
        ${this.renderSummary()}
        ${this.renderAgentBreakdown()}
        ${this.renderPhaseBreakdown()}
        ${this.renderOptimization()}
      </div>
    `;

    container.innerHTML = html;
    container.style.display = 'block';

    // Animate expansion
    this.animate();
  }

  renderSummary() {
    const { total_time_ms, turns_used, turns_allocated, status } = this.timingData;
    const efficiency = (turns_used / turns_allocated) * 100;

    return `
      <div class="timing-summary">
        <h3>📊 Summary</h3>
        <div class="stats">
          <span>Total Time: ${this.formatTime(total_time_ms)}</span>
          <span>Turns: ${turns_used} / ${turns_allocated} (${efficiency.toFixed(0)}%)</span>
          <span>Efficiency: ${this.getEfficiencyLabel(efficiency)}</span>
        </div>
      </div>
    `;
  }

  renderAgentBreakdown() {
    const { agents, total_time_ms } = this.timingData;

    // Sort by time descending
    agents.sort((a, b) => b.total_duration_ms - a.total_duration_ms);

    const rows = agents.map(agent => {
      const percentage = (agent.total_duration_ms / total_time_ms) * 100;
      return `
        <tr>
          <td>${agent.name}</td>
          <td>${this.formatTime(agent.total_duration_ms)}</td>
          <td>${percentage.toFixed(0)}%</td>
          <td>${agent.task_count}</td>
          <td>${this.renderBar(percentage)}</td>
        </tr>
      `;
    }).join('');

    return `
      <div class="timing-agents">
        <h3>👤 Time by Agent</h3>
        <table>
          <thead>
            <tr>
              <th>Agent</th>
              <th>Time</th>
              <th>% of Total</th>
              <th>Tasks</th>
              <th></th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    `;
  }

  renderPhaseBreakdown() {
    const { phases, total_time_ms } = this.timingData;

    const rows = phases.map(phase => {
      const percentage = (phase.duration_ms / total_time_ms) * 100;
      return `
        <tr>
          <td>${phase.name}</td>
          <td>${this.formatTime(phase.duration_ms)}</td>
          <td>${percentage.toFixed(0)}%</td>
          <td>${phase.agent}</td>
          <td>${this.renderBar(percentage)}</td>
        </tr>
      `;
    }).join('');

    return `
      <div class="timing-phases">
        <h3>🔄 Time by Phase</h3>
        <table>
          <thead>
            <tr>
              <th>Phase</th>
              <th>Time</th>
              <th>% of Total</th>
              <th>Agent</th>
              <th></th>
            </tr>
          </thead>
          <tbody>${rows}</tbody>
        </table>
      </div>
    `;
  }

  renderOptimization() {
    const { turns_used, turns_allocated, status } = this.timingData;

    if (status !== 'complete') {
      return ''; // Only show for completed projects
    }

    const efficiency = (turns_used / turns_allocated) * 100;
    const recommendation = this.calculateRecommendation(turns_used, turns_allocated);
    const avgEfficiency = this.getHistoricalAverageEfficiency();

    return `
      <div class="timing-optimization">
        <h3>💡 Turn Optimization</h3>
        <p>You allocated ${turns_allocated} turns but only used ${turns_used} (${efficiency.toFixed(0)}%)</p>
        <p>✅ Recommendation: Allocate ${recommendation} turns next time</p>
        ${avgEfficiency ? `<p>📈 Avg efficiency across projects: ${avgEfficiency.toFixed(0)}%</p>` : ''}
      </div>
    `;
  }

  formatTime(ms) {
    if (ms < 1000) return `${ms}ms`;
    if (ms < 60000) return `${(ms / 1000).toFixed(0)}s`;
    if (ms < 3600000) {
      const m = Math.floor(ms / 60000);
      const s = Math.floor((ms % 60000) / 1000);
      return `${m}m ${s}s`;
    }
    const h = Math.floor(ms / 3600000);
    const m = Math.floor((ms % 3600000) / 60000);
    const s = Math.floor((ms % 60000) / 1000);
    return `${h}h ${m}m ${s}s`;
  }

  renderBar(percentage) {
    const width = Math.min(100, percentage);
    return `<div class="percentage-bar"><div class="fill" style="width: ${width}%"></div></div>`;
  }

  getEfficiencyLabel(efficiency) {
    if (efficiency < 50) return '⚠️ Over-allocated';
    if (efficiency < 70) return 'ℹ️ Good';
    if (efficiency < 90) return '✅ Excellent';
    if (efficiency <= 100) return '⚠️ Tight';
    return '❌ Under-allocated';
  }

  calculateRecommendation(used, allocated) {
    // Add 10% buffer
    return Math.ceil(used * 1.1 / 10) * 10; // Round to nearest 10
  }
}
```

## API endpoint needed

**GET /api/projects/{id}/timing**
- Request: None
- Response:
  ```json
  {
    "project_id": "uuid",
    "project_name": "my-project",
    "status": "complete",
    "total_time_ms": 2535000,
    "turns_used": 180,
    "turns_allocated": 200,
    "agents": [
      {
        "name": "Developer",
        "total_duration_ms": 1530000,
        "task_count": 8
      },
      {
        "name": "Cowboy",
        "total_duration_ms": 495000,
        "task_count": 3
      }
    ],
    "phases": [
      {
        "name": "Development",
        "duration_ms": 1530000,
        "agent": "Developer"
      },
      {
        "name": "Planning",
        "duration_ms": 495000,
        "agent": "Cowboy"
      }
    ]
  }
  ```

## Success criteria

- [ ] Clicking project row expands timing breakdown
- [ ] Clicking again collapses timing breakdown
- [ ] Expand icon (▶/▼) indicates state correctly
- [ ] Expand/collapse animation is smooth
- [ ] Summary section shows total time and turn usage
- [ ] Efficiency label matches percentage correctly
- [ ] Agent breakdown table shows all agents
- [ ] Agents sorted by time spent (descending)
- [ ] Time formatted correctly (ms/s/m/h)
- [ ] Percentage calculated correctly
- [ ] Percentage bars rendered with correct width
- [ ] Phase breakdown shows all phases
- [ ] Phases in chronological order
- [ ] Turn optimization shows for completed projects only
- [ ] Turn recommendation calculated with 10% buffer
- [ ] Historical average shown if available
- [ ] Timing data fetched from API
- [ ] Loading indicator shown during fetch
- [ ] Multiple projects can be expanded simultaneously
- [ ] Expand state maintained during dashboard refresh
- [ ] Works for running projects (shows partial data)
- [ ] Works for completed projects (shows full data)

## Testing notes

Terry should create Puppeteer tests that:
1. Click project row to expand
2. Verify timing breakdown appears
3. Verify all sections present
4. Verify data is accurate
5. Click to collapse
6. Verify timing breakdown disappears
7. Test with running project (partial data)
8. Test with completed project (full data)
9. Test expanding multiple projects
10. Take screenshots of expanded state

## Dependencies

- Sub-issue 2.1 (Dashboard UI) - project rows
- Sub-issue 3.1 (Log Parser) - timing data
- Sub-issue 3.2 (Framework Logging) - timing markers

## Files to create/modify

**Create:**
- `/web/static/css/timing-display.css` - Timing styles
- `/web/static/js/timing-display.js` - Timing JavaScript

**Modify:**
- `/web/static/js/dashboard.js` - Integrate expandable rows
- `/web/server/app.py` - Add `/api/projects/{id}/timing` endpoint

## Notes

- Timing data comes from log parser (sub-issue 3.1)
- All times should be real Claude execution time
- Efficiency calculation helps users optimize allocations
- Visual bars make data scannable at a glance
- Keep historical data for average efficiency calculation
- Consider caching timing data (expensive to parse)
