import unittest
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
class TestLatticeDeformation(unittest.TestCase):
    def test_lattice_deformation_plot1(self):
        metric_df = pd.read_csv("./deformation.csv")

        metric_df = metric_df.query("lattice == 'L2'")

        fig, ax = plt.subplots(figsize=[3.5, 2.8])
        plt.subplots_adjust(left=0.21, bottom=0.10, right=0.97, top=0.97)

        sns.scatterplot(data=metric_df, x='lat', y='lattice-stretch', hue='constellation')

        plt.ylabel('Deformation ratio (%)', fontsize=12)
        plt.xlabel('Latitude (deg)', fontsize=12)
        plt.show()

    def test_lattice_deformation_plot(self):
        metric_df = pd.read_csv("./deformation.csv")
        metric_df = metric_df.query("constellation == 'OneWeb'")

        fig, ax = plt.subplots(figsize=[3.5, 2.8])
        plt.subplots_adjust(left=0.21, bottom=0.10, right=0.97, top=0.97)

        sns.scatterplot(data=metric_df, x='lat', y='lattice-stretch', hue='Phase factor')

        plt.ylabel('Deformation ratio (%)', fontsize=12)
        plt.xlabel('Latitude (deg)', fontsize=12)
        plt.show()