import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", sql_output="pandas")


@app.cell
def _():
    import marimo as mo


    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Welcome to the SRTM.py tutorial.

    Please execute all code cells in order and have fun trying it out yourself!
    """)
    return


@app.cell
def _(mo):
    mo.image(
        src="images/Hauptbahnhof_to_Uhrturm.png",
        width=600
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Imagine you are an 80-year-old Carinthian lady who has recently discovered the wonders of the new Koralmbahn. With Graz now practically on your doorstep, you decide to take a little day trip. Upon arriving at Hauptbahnhof, your first mission is to visit the city's most famous landmark: the Uhrturm on Schlossberg.

    However, walking is no longer quite as effortless as it used to be, especially when it comes to going uphill. Being a surprisingly GIS-savvy grandmother, your first instinct is to create an elevation profile using a Digital Elevation Model.
    """)
    return


@app.cell
def _(mo):
    mo.image(
        src="images/GIS_Steiermark.png",
        width=500
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Unfortunately, after navigating through the seemingly endless possibilities of the GIS Steiermark website, you find yourself completely lost. Meanwhile, your trusty old laptop is already struggling with the sheer amount of data you are trying to download.

    Surely, there must be a simpler way to retrieve elevation data without downloading and processing an entire raster dataset?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### This is where SRTM.py comes into play.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Beyond 2D GIS: Creating Elevation Profiles with SRTM.py

    In many GIS analyses, we work with two-dimensional spatial
    data. However, depending on the research question, elevation
    can also play an important role.

    In this tutorial, I want to introduce SRTM.py, a Python
    library that allows us to easily retrieve elevation data
    based on geographic coordinates.

    As a practical example, we will create an elevation profile
    along a walking route from Graz Hauptbahnhof to the Uhrturm.
    For this, we will combine SRTM.py with some of the libraries
    we have already worked with in this course.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. Introduction to SRTM.py

    SRTM stands for Shuttle Radar Topography Mission, which
    collected near-global elevation data in February 2000
    using radar technology.

    Some characteristics of the dataset are:

    - Spatial resolution: approximately 30–90 m, depending on the product
    - Geographic coverage: 60° N to 56° S
    - Elevation unit: metres above sea level
    - Data format: raster

    What makes SRTM.py particularly useful is that we do not
    have to manually search for, download or process elevation
    rasters. The library automatically downloads and caches
    the required elevation tiles.

    The library can be installed using `uv add SRTM.py`.

    [More information and documentation](https://github.com/tkrajina/srtm.py)
    """)
    return


@app.cell
def _(mo):
    mo.image(
        src="images/STS_99_Logo.png",
        width=200
    )
    return


@app.cell
def _():
    import srtm
    import osmnx as ox
    import networkx as nx
    import geopandas as gpd
    import numpy as np
    import matplotlib.pyplot as plt
    from shapely.geometry import LineString

    return LineString, gpd, np, nx, ox, plt, srtm


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Retrieving elevation data

    Before looking at an entire route, let's start with a
    simple example.

    First, we initialize SRTM.py using `get_data()`.
    We can then use the `get_elevation()` function to retrieve
    the elevation of any location within the available coverage.

    The only information we need is the latitude and longitude
    of the location in WGS 84 (EPSG:4326).

    For our first example, we use Graz Hauptbahnhof.
    """)
    return


@app.cell
def _(srtm):
    # Initialize SRTM.py
    elevation_data = srtm.get_data()

    # Retrieve elevation at Graz Hauptbahnhof
    elevation = elevation_data.get_elevation(47.0725, 15.4168)

    print(f"Elevation at Hauptbahnhof: {elevation} m")
    return (elevation_data,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Comparing two locations

    Of course, we can also apply the same function to multiple
    locations.

    Since our final goal is to create an elevation profile
    between Hauptbahnhof and the Uhrturm, we can already
    compare the elevations of our starting point and destination.
    """)
    return


@app.cell
def _(elevation_data):
    locations = {
        "Hauptbahnhof": (47.0725, 15.4168),
        "Uhrturm": (47.0753, 15.4374)
    }

    for name, (lat, lon) in locations.items():
        print(f"{name}: {elevation_data.get_elevation(lat, lon)} m")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. Creating a walking route

    Knowing the elevation of our starting point and destination
    is useful, but it does not tell us how the elevation changes
    along the actual route.

    To look at this in more detail, we first need to create a
    walking route between the two locations.

    For this, we use OSMnx to retrieve the pedestrian network
    of Graz and NetworkX to calculate the shortest route based
    on distance.
    """)
    return


@app.cell
def _(nx, ox):
    # Retrieve the pedestrian network
    G = ox.graph_from_place("Graz, Austria", network_type="walk")

    # Find the nearest network nodes
    start = ox.distance.nearest_nodes(G, X=15.4168, Y=47.0725)
    end = ox.distance.nearest_nodes(G, X=15.4374, Y=47.0753)

    # Calculate the shortest walking route
    route = nx.shortest_path(G, start, end, weight="length")

    # Visualize the route
    route_fig, route_ax = ox.plot_graph_route(
        G,
        route,
        node_size=0,
        show=False,
        close=False
    )

    route_fig
    return G, route


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Sampling elevation along the route

    Now we can combine our walking route with SRTM.py.

    Instead of only retrieving elevation values for the start
    and end points, we want to retrieve them at regular
    intervals along the entire route.

    To do this, we:

    1. Extract the route geometry.
    2. Project it into UTM Zone 33N (EPSG:32633) to work in metres.
    3. Generate sampling points every 5 metres.
    4. Transform the points back to WGS 84.
    5. Retrieve the elevation of each point using SRTM.py.

    The last step is where SRTM.py allows us to integrate
    elevation data into our existing GIS workflow.
    """)
    return


@app.cell
def _(G, LineString, elevation_data, gpd, np, ox, route):
    # Extract and project route geometry
    route_edges = ox.routing.route_to_gdf(G, route)
    route_edges = route_edges.to_crs(epsg=32633)

    route_line = LineString([
        coord
        for geom in route_edges.geometry
        for coord in geom.coords
    ])

    # Generate sampling points every 5 metres
    distances = np.append(
        np.arange(0, route_line.length, 5),
        route_line.length
    )

    points = [route_line.interpolate(d) for d in distances]

    # Transform points back to WGS 84
    sample_points = gpd.GeoSeries(
        points, crs="EPSG:32633"
    ).to_crs(epsg=4326)

    # Retrieve elevation values using SRTM.py
    elevations = [
        elevation_data.get_elevation(p.y, p.x)
        for p in sample_points
    ]
    return distances, elevations


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Visualizing the elevation profile

    Now that we have both the distance along the route and
    the corresponding elevation values, we can visualize
    them using Matplotlib.

    The resulting elevation profile allows us to identify
    where the route is relatively flat and where the ascent
    towards the Uhrturm begins.

    This provides us with information about the route that
    would not be visible in a conventional 2D map.
    """)
    return


@app.cell
def _(distances, elevations, plt):
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(distances, elevations, color="forestgreen", linewidth=2)

    ax.fill_between(
        distances, elevations, min(elevations),
        color="forestgreen", alpha=0.15
    )

    ax.set_xlabel("Distance along route (m)")
    ax.set_ylabel("Elevation (m a.s.l.)")
    ax.set_title("Elevation Profile: Hauptbahnhof to Uhrturm")
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.show()
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Route statistics

    Besides visualizing the elevation profile, we can also use
    the retrieved elevation values to calculate some additional
    information about the route.

    An interesting distinction is the difference between
    the net elevation gain and the cumulative ascent.
    While the first only considers the starting and final
    elevation, the second includes all uphill sections
    along the route.
    """)
    return


@app.cell
def _(distances, elevations, np):
    print(f"Route length: {distances[-1]:.0f} m")
    print(f"Starting elevation: {elevations[0]} m")
    print(f"Final elevation: {elevations[-1]} m")
    print(f"Elevation difference: {elevations[-1] - elevations[0]} m")

    ascent = np.sum(np.maximum(np.diff(elevations), 0))

    print(f"Cumulative ascent: {ascent:.0f} m")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. Limitations and potential applications

    Although SRTM.py provides an easy way to access elevation
    data, there are some limitations to consider:

    - The spatial resolution limits the level of detail
    - Buildings and vegetation can influence elevation values
    - Small terrain features, such as individual stairs
      may not be represented accurately
    - Cumulative ascent may be influenced by elevation errors

    Nevertheless, this approach could be useful for different
    GIS applications, such as pedestrian accessibility,
    cycling route planning or hiking route assessment.

    ## 7. Conclusion

    With only a few lines of additional code, SRTM.py allows
    us to extend an existing 2D GIS workflow by integrating
    elevation data without having to manually process
    digital elevation models.
    """)
    return


if __name__ == "__main__":
    app.run()
