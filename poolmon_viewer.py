import re
import os, sys, datetime
import numpy as np
import plotly.express as px
import pandas as pd
import pickle

line_pattern = re.compile(r"\s+(\S+)\s+(\S+)" + r"\s+(\d+)" * 5 + r"\s+")
col_names_to_iCol = {
    "Allocs": 0,
    "Frees": 1,
    "Diff": 2,
    "Bytes": 3,
    "Per Alloc": 4,
}


def read_poolmon_snapshot(fname: str):
    data = {}
    with open(fname, "r") as f:
        lines = f.readlines()
    for line in lines:
        # print(line)
        ma = line_pattern.match(line)
        # print(ma)
        if ma:
            key = (ma.group(1), ma.group(2))
            val = [int(ma.group(i)) for i in range(3, 8)]
            data[key] = val
    return data


def print_poolmon_snapshot(
    data: dict[tuple[str, str], list[int]], sort_by: str = None, firstN: int = None
):
    data_list = list(data.items())
    if sort_by is not None:
        iCol = col_names_to_iCol[sort_by]
        data_list = sorted(data_list, key=lambda v: v[1][iCol], reverse=True)
    if firstN is not None:
        data_list = data_list[0:firstN]

    for line in data_list:
        print(f"{line[0][0]:5}{line[0][1]:5}" + "".join([f"{v:15}" for v in line[1]]))


class PoolmonSeries:
    def __init__(self):
        pass

    def read(self, base_path: str):
        assert os.path.exists(base_path)

        file_list = os.listdir(base_path)
        file_list = filter(lambda s: s.endswith(".poolmon.txt"), file_list)
        file_list = sorted(file_list)
        data_list = []
        for file in file_list:
            print(file)
            data_list.append(
                (
                    file.removesuffix(".poolmon.txt"),
                    read_poolmon_snapshot(os.path.join(base_path, file)),
                )
            )
        self.data_list = data_list

    def plot_item(self, name: str, paged=False, col: str = "Bytes"):
        data = []
        ts = []
        kq = (name, "Paged" if paged else "Nonp")
        iCol = col_names_to_iCol[col]
        for timestamp, d in self.data_list:
            ts.append(timestamp)
            data.append(d[kq])
        data = np.array(data)
        df = pd.DataFrame(
            {
                "timestamp": ts,
                "Allocs": data[:, 0],
                "Frees": data[:, 1],
                "Diff": data[:, 2],
                "Bytes": data[:, 3],
                "Per Alloc": data[:, 4],
            }
        )
        df["timestamp_DT"] = df["timestamp"].apply(
            lambda x: datetime.datetime.strptime(x, "%Y-%m-%d_%H%M%S")
        )
        fig = px.line(df, x="timestamp_DT", y=col, title=f"{name}: {col}")
        fig.show()

    def save_data(self, fname: str):
        with open(fname, "wb") as f:
            pickle.dump(self.data_list, f)

    def read_data(self, fname: str):
        with open(fname, "rb") as f:
            self.data_list = pickle.load(f)


if __name__ == "__main__":

    import argparse

    parser = argparse.ArgumentParser("poolmon_viewer")
    parser.add_argument("file")
    parser.add_argument("--first", type=int, default=20)
    parser.add_argument("--sort", type=str, default="Bytes")
    parser.add_argument("--name", "-n")
    parser.add_argument("--col", "-c", default="Bytes")
    parser.add_argument("--paged", "-p", action="store_true")
    parser.add_argument("--out", "-o", default="poolmon_series.pickle")

    args = parser.parse_args()

    if args.file.endswith(".poolmon.txt"):
        d = read_poolmon_snapshot(args.file)
        print_poolmon_snapshot(d, sort_by=args.sort, firstN=args.first)
    else:
        if args.col not in col_names_to_iCol:
            raise ValueError()
        series = PoolmonSeries()
        if args.file.endswith((".pickle", ".pkl")):
            series.read_data(args.file)
        else:
            series.read(args.file)
            series.save_data(args.out)
        if not isinstance(args.name, str):
            raise ValueError(f"args.name {args.name} bad")
        series.plot_item(name=args.name, paged=args.paged, col=args.col)
