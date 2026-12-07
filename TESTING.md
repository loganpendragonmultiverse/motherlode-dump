# Testing

For the geography release, use Python 3.10 or newer. The test suite is local and uses synthetic fixtures:

```sh
python -m unittest discover -s modules/geography -p 'test_*.py' -v
```

The tests check geometry at the antimeridian, tile membership and boundaries, package verification and tamper rejection, road metadata, and a retention estimate that does not delete files. They do not contact a map provider or depend on the original game server.
