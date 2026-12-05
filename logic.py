import sqlite3
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature


class DB_Map():
    def __init__(self, database):
        self.database = database

    def create_user_table(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.commit()

    def add_city(self, user_id, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                city_id = city_data[0]
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_id))
                conn.commit()
                return 1
            else:
                return 0

    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))
            cities = [row[0] for row in cursor.fetchall()]
            return cities

    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT lat, lng
                            FROM cities  
                            WHERE city = ?''', (city_name,))
            coordinates = cursor.fetchone()
            return coordinates

    def create_graph(self, path, cities, marker_color='r', land_color='lightgreen',
                     ocean_color='lightblue', rivers=True, lakes=True, borders=True):
        ax = plt.axes(projection=ccrs.PlateCarree())

        # Kara, okyanus ve coğrafi özellikler
        ax.add_feature(cfeature.OCEAN, facecolor=ocean_color)
        ax.add_feature(cfeature.LAND, facecolor=land_color)
        ax.add_feature(cfeature.COASTLINE, linewidth=0.6)

        if borders:
            ax.add_feature(cfeature.BORDERS, linestyle=':', linewidth=0.5)
        if lakes:
            ax.add_feature(cfeature.LAKES, facecolor=ocean_color, edgecolor='blue', linewidth=0.5)
        if rivers:
            ax.add_feature(cfeature.RIVERS, edgecolor='blue', linewidth=0.8)

        # İsteğe bağlı kabartma/dağ dokusu için: ax.stock_img()

        for city in cities:
            coordinates = self.get_coordinates(city)
            if coordinates:
                lat, lng = coordinates
                plt.plot([lng], [lat], color=marker_color, linewidth=1, marker='o', markersize=5,
                         transform=ccrs.Geodetic())
                plt.text(lng + 3, lat + 12, city, horizontalalignment='left', transform=ccrs.Geodetic())

        plt.savefig(path, bbox_inches='tight', dpi=150)
        plt.close()

    def draw_distance(self, city1, city2):
        city1_coords = self.get_coordinates(city1)
        city2_coords = self.get_coordinates(city2)
        fig, ax = plt.subplots(subplot_kw={'projection': ccrs.PlateCarree()})
        ax.add_feature(cfeature.OCEAN, facecolor='lightblue')
        ax.add_feature(cfeature.LAND, facecolor='lightgreen')
        ax.add_feature(cfeature.COASTLINE, linewidth=0.6)
        ax.add_feature(cfeature.RIVERS, edgecolor='blue', linewidth=0.8)
        plt.plot([city1_coords[1], city2_coords[1]], [city1_coords[0], city2_coords[0]], color='red', linewidth=2,
                 marker='o', transform=ccrs.Geodetic())
        plt.text(city1_coords[1] + 3, city1_coords[0] + 12, city1, horizontalalignment='left',
                 transform=ccrs.Geodetic())
        plt.text(city2_coords[1] + 3, city2_coords[0] + 12, city2, horizontalalignment='left',
                 transform=ccrs.Geodetic())
        plt.savefig('distance_map.png', bbox_inches='tight', dpi=150)
        plt.close()


if __name__ == "__main__":
    m = DB_Map("database.db")
    m.create_user_table()
