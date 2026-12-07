import http.client
import argparse
from urllib.parse import urlencode
import json

def connectionsnSuch():
  conn = http.client.HTTPSConnection("streaming-availability.p.rapidapi.com")
  return conn

# do not share this api key, do not put this in github!!!
headers = {
    'x-rapidapi-key': "secret",
    'x-rapidapi-host': "streaming-availability.p.rapidapi.com"
}

def addArgs():
    parser = argparse.ArgumentParser(
        description="Request streaming services data."
    )

    endpoints = parser.add_subparsers(
        dest="endpoint",
        required=True
    )

    # SHOWS
    shows = endpoints.add_parser(
        "shows",
        help="Search and retrieve shows"
    )

    show_operations = shows.add_subparsers(
        dest="operation",
        required=True
    )

    # Shows: Search by filters
    search = show_operations.add_parser(
        "search",
        help="Search shows using filters"
    )

    search.add_argument("--country", required=True)
    search.add_argument("--cursor")
    search.add_argument("--output_language", default="en")

    search.add_argument("--year_max", type=int)
    search.add_argument("--year_min", type=int)

    search.add_argument(
        "--series_granularity",
        choices=["show", "season", "episode"],
        default="show"
    )

    search.add_argument("--genres")
    search.add_argument(
        "--genres_relation",
        choices=["and", "or"],
        default="and"
    )

    search.add_argument(
        "--order_direction",
        choices=["asc", "desc"],
        default="asc"
    )
    search.add_argument("--order_by", default="original_title")

    search.add_argument("--show_original_language")
    search.add_argument("--keyword")
    search.add_argument("--catalogs")

    search.add_argument(
        "--rating_max",
        type=int,
        choices=range(0, 101)
    )
    search.add_argument(
        "--rating_min",
        type=int,
        choices=range(0, 101)
    )

    search.add_argument(
        "--show_type",
        choices=["movie", "series"]
    )

    # Shows: Search by title
    title = show_operations.add_parser(
        "search-title",
        help="Search shows by title"
    )

    title.add_argument("--country", required=True)
    title.add_argument("--title", required=True)

    title.add_argument(
        "--series_granularity",
        choices=["show", "season", "episode"],
        default="show"
    )

    title.add_argument(
        "--show_type",
        choices=["movie", "series"]
    )

    title.add_argument("--output_language", default="en")

    # Shows: Get show
    get_show = show_operations.add_parser(
        "get",
        help="Get a show by ID"
    )

    get_show.add_argument("id")
    get_show.add_argument("--output_language", default="en")

    get_show.add_argument(
        "--series_granularity",
        choices=["show", "season", "episode"],
        default="episode"
    )

    get_show.add_argument("--country")

    # COUNTRIES
    countries = endpoints.add_parser(
        "countries",
        help="Retrieve countries"
    )

    country_operations = countries.add_subparsers(
        dest="operation",
        required=True
    )

    # Countries: Get all countries
    country_operations.add_parser(
        "list",
        help="Get supported countries"
    ).add_argument("--output_language", default="en")

    # Countries: Get a specific country
    get_country = country_operations.add_parser(
        "get",
        help="Get a specific country"
    )

    get_country.add_argument("country_code")
    get_country.add_argument("--output_language", default="en")

    # GENRES
    genres = endpoints.add_parser(
        "genres",
        help="Retrieve genres"
    )

    genres.add_argument("--output_language", default="en")

    # CHANGES
    changes = endpoints.add_parser(
        "changes",
        help="Retrieve streaming catalog changes"
    )

    changes.add_argument("--country", required=True)

    changes.add_argument(
        "--change_type",
        required=True,
        choices=["new", "removed", "updated", "expiring", "upcoming"]
    )

    changes.add_argument(
        "--item_type",
        required=True,
        choices=["show"]
    )

    changes.add_argument(
        "--show_type",
        choices=["movie", "series"]
    )

    changes.add_argument("--output_language", default="en")
    changes.add_argument("--cursor")

    changes.add_argument(
        "--order_direction",
        choices=["asc", "desc"],
        default="asc"
    )

    changes.add_argument(
        "--include_unknown_dates",
        action="store_true"
    )

    changes.add_argument("--from", dest="from_date", type=int)
    changes.add_argument("--to", dest="to_date", type=int)

    changes.add_argument("--catalogs")

    # OUTPUT
    parser.add_argument(
        "--format",
        choices=["printtocli", "txt"],
        default="printtocli"
    )

    return parser.parse_args()


def buildParams(args, conn):
    args = addArgs()

    if args.endpoint == "shows":

        if args.operation == "search":
            path = "/shows/search/filters"
            query_params = vars(args).copy()

        elif args.operation == "search-title":
            path = "/shows/search/title"
            query_params = vars(args).copy()

        elif args.operation == "get":
            path = f"/shows/{args.id}"
            query_params = vars(args).copy()


    elif args.endpoint == "countries":

        if args.operation == "list":
            path = "/countries"
            query_params = vars(args).copy()

        elif args.operation == "get":
            path = f"/countries/{args.country_code}"
            query_params = vars(args).copy()


    elif args.endpoint == "genres":
        path = "/genres"
        query_params = vars(args).copy()

    elif args.endpoint == "changes":
        path = "/changes"
        query_params = vars(args).copy()

    # Build the request URL
    query_params = {
    key: value
    for key, value in vars(args).items()
    if value is not None
    and key not in ["endpoint", "operation", "format"]
    }

    query = urlencode(query_params)
    request_path = f"{path}?{query}" if query else path
    # Send GET request
    conn.request("GET", request_path, headers=headers)

    # Read the response
    res = conn.getresponse()
    data = res.read()
    return data

def printResponse(data, args):

    if args.format == 'txt':
        file_name = f"Movie-Output.txt"
        # Parse and save the response
        parsed_data = json.loads(data.decode("utf-8"))
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump(parsed_data, file, indent=4)
    elif args.format == 'printtocli': 
        print(data.decode("utf-8"))
    else:
        print("Error")


def main():
    print("Running Program.")
    # create args and such
    argue = addArgs()

    print("Getting connection.")
    # get connection
    connection = connectionsnSuch()

    print("Building Params.")
    # build params
    data = buildParams(argue, connection)

    print("printing Response.")
    # do something with the response
    printResponse(data, argue)

if __name__ == "__main__":
    main()
    print("Finished.")
