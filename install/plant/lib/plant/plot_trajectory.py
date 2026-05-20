#!/usr/bin/env python3
"""
Plots drone 3D trajectory from saved CSV file.
Includes time-based coloring and interactive visualization using Plotly.
"""

import csv
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path as PathlibPath
import sys


def plot_trajectory(csv_file=None):
    """
    Plot 3D drone trajectory from CSV file using Plotly.
    
    Args:
        csv_file: Path to CSV file. If None, looks for /tmp/drone_trajectory.csv
    """
    if csv_file is None:
        csv_file = '/tmp/drone_trajectory.csv'
    
    csv_path = PathlibPath(csv_file)
    
    if not csv_path.exists():
        print(f"Error: Trajectory file not found at {csv_file}")
        print("Make sure trajectory_recorder node ran during simulation.")
        return
    
    # Read CSV data
    times = []
    positions = {'x': [], 'y': [], 'z': []}
    
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            times.append(float(row['time_sec']))
            positions['x'].append(float(row['x']))
            positions['y'].append(float(row['y']))
            positions['z'].append(float(row['z']))
    
    if not times:
        print("No trajectory data found in CSV file.")
        return
    
    times_array = np.array(times)
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=('3D Trajectory (Time-Colored)',
                       'Top-Down View (XY Plane)',
                       'Position Components vs Time',
                       'Altitude vs Time'),
        specs=[[{'type': 'scatter3d'}, {'type': 'scatter'}],
               [{'type': 'scatter'}, {'type': 'scatter'}]]
    )
    
    # Normalize time for color mapping (0-1)
    time_normalized = (times_array - times_array.min()) / (times_array.max() - times_array.min() + 1e-6)
    
    # 3D Trajectory plot
    fig.add_trace(
        go.Scatter3d(
            x=positions['x'],
            y=positions['y'],
            z=positions['z'],
            mode='markers+lines',
            marker=dict(
                size=3,
                color=times_array,
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(
                    title='Time (s)',
                    x=0.46,
                    len=0.4,
                    y=0.75
                ),
                line=dict(width=0.5)
            ),
            line=dict(color='rgba(0,100,200,0.3)', width=1),
            name='Trajectory'
        ),
        row=1, col=1
    )
    
    # Add start and end markers
    fig.add_trace(
        go.Scatter3d(
            x=[positions['x'][0]],
            y=[positions['y'][0]],
            z=[positions['z'][0]],
            mode='markers',
            marker=dict(size=10, color='green', symbol='circle'),
            name='Start',
            showlegend=True
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter3d(
            x=[positions['x'][-1]],
            y=[positions['y'][-1]],
            z=[positions['z'][-1]],
            mode='markers',
            marker=dict(size=10, color='red', symbol='square'),
            name='End',
            showlegend=True
        ),
        row=1, col=1
    )
    
    # Top-Down View (XY plane)
    fig.add_trace(
        go.Scatter(
            x=positions['x'],
            y=positions['y'],
            mode='markers+lines',
            marker=dict(
                size=4,
                color=times_array,
                colorscale='Viridis',
                showscale=False
            ),
            line=dict(color='rgba(0,100,200,0.3)', width=1),
            name='XY Path',
            showlegend=False
        ),
        row=1, col=2
    )
    
    # Start/End markers for XY
    fig.add_trace(
        go.Scatter(
            x=[positions['x'][0]],
            y=[positions['y'][0]],
            mode='markers',
            marker=dict(size=10, color='green', symbol='circle'),
            name='Start (XY)',
            showlegend=False
        ),
        row=1, col=2
    )
    
    fig.add_trace(
        go.Scatter(
            x=[positions['x'][-1]],
            y=[positions['y'][-1]],
            mode='markers',
            marker=dict(size=10, color='red', symbol='square'),
            name='End (XY)',
            showlegend=False
        ),
        row=1, col=2
    )
    
    # Position vs Time
    fig.add_trace(
        go.Scatter(x=times, y=positions['x'], name='X', line=dict(color='red', width=2)),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=positions['y'], name='Y', line=dict(color='green', width=2)),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=times, y=positions['z'], name='Z', line=dict(color='blue', width=2)),
        row=2, col=1
    )
    
    # Altitude vs Time
    fig.add_trace(
        go.Scatter(
            x=times,
            y=positions['z'],
            fill='tozeroy',
            name='Altitude',
            line=dict(color='blue', width=2),
            fillcolor='rgba(0,100,255,0.2)',
            showlegend=False
        ),
        row=2, col=2
    )
    
    # Update layout
    fig.update_xaxes(title_text='X (m)', row=1, col=2)
    fig.update_yaxes(title_text='Y (m)', row=1, col=2)
    fig.update_xaxes(title_text='Time (s)', row=2, col=1)
    fig.update_yaxes(title_text='Position (m)', row=2, col=1)
    fig.update_xaxes(title_text='Time (s)', row=2, col=2)
    fig.update_yaxes(title_text='Height Z (m)', row=2, col=2)
    
    fig.update_scenes(
        xaxis_title='X (m)',
        yaxis_title='Y (m)',
        zaxis_title='Z (m)',
        row=1, col=1
    )
    
    # Flight statistics
    distance = calculate_distance(positions)
    stats_text = (
        f"<b>Flight Statistics</b><br>"
        f"Duration: {times[-1]:.2f} s<br>"
        f"Total Distance: {distance:.2f} m<br>"
        f"Max Height: {max(positions['z']):.2f} m<br>"
        f"Min Height: {min(positions['z']):.2f} m<br>"
        f"Final Position: ({positions['x'][-1]:.2f}, {positions['y'][-1]:.2f}, {positions['z'][-1]:.2f})"
    )
    
    fig.add_annotation(
        text=stats_text,
        xref='paper', yref='paper',
        x=0.02, y=0.02,
        showarrow=False,
        bgcolor='rgba(255,255,200,0.8)',
        bordercolor='black',
        borderwidth=1,
        font=dict(size=11, family='monospace'),
        align='left'
    )
    
    fig.update_layout(
        title_text='Drone 3D Trajectory Analysis',
        height=1000,
        showlegend=True,
        hovermode='closest'
    )
    
    # Save to HTML
    output_file = '/tmp/drone_trajectory_plot.html'
    fig.write_html(output_file)
    print(f"Interactive plot saved to {output_file}")
    print(f"Open this file in your browser to view the 3D trajectory!")
    
    # Also save as static image if kaleido is available
    try:
        output_image = '/tmp/drone_trajectory_plot.png'
        fig.write_image(output_image)
        print(f"Static image saved to {output_image}")
    except Exception as e:
        print(f"Note: Could not save as PNG (kaleido not installed): {e}")
        print("The HTML file is still available for viewing.")
    
    # Show plot (opens in default browser)
    fig.show()


def calculate_distance(positions):
    """Calculate total distance traveled"""
    distance = 0
    for i in range(1, len(positions['x'])):
        dx = positions['x'][i] - positions['x'][i-1]
        dy = positions['y'][i] - positions['y'][i-1]
        dz = positions['z'][i] - positions['z'][i-1]
        distance += np.sqrt(dx**2 + dy**2 + dz**2)
    return distance


if __name__ == '__main__':
    csv_file = sys.argv[1] if len(sys.argv) > 1 else None
    plot_trajectory(csv_file)


def calculate_distance(positions):
    """Calculate total distance traveled"""
    distance = 0
    for i in range(1, len(positions['x'])):
        dx = positions['x'][i] - positions['x'][i-1]
        dy = positions['y'][i] - positions['y'][i-1]
        dz = positions['z'][i] - positions['z'][i-1]
        distance += np.sqrt(dx**2 + dy**2 + dz**2)
    return distance


if __name__ == '__main__':
    csv_file = sys.argv[1] if len(sys.argv) > 1 else None
    plot_trajectory(csv_file)
