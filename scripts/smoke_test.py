from postulator.api_tools import create_postulation, get_postulation, list_postulations, search_postulations

sample = {
    "@id": "https://example.org/p/abc",
    "@type": "Conjecture",
    "title": "ABC Conjecture",
    "statement": "For ε>0, ..."
}

print("create_postulation:", create_postulation(sample))
print("get_postulation:", get_postulation(sample["@id"]))
print("list_postulations count:", len(list_postulations()))
print("search_postulations('ABC'):", search_postulations("ABC"))
