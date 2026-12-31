from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import geolocate_photos


def test_interpolate_when_later_track_comes_first(tmp_path, monkeypatch):
    path = tmp_path / "tracks.gpx"
    path.write_text("""<gpx xmlns="http://www.topografix.com/GPX/1/1" version="1.1" creator="test">
    <trk><trkseg>
      <trkpt lat="41" lon="12"><time>2026-07-01T13:00:00Z</time></trkpt>
      <trkpt lat="41" lon="13"><time>2026-07-01T13:10:00Z</time></trkpt>
    </trkseg></trk>
    <trk><trkseg>
      <trkpt lat="40" lon="10"><time>2026-07-01T12:00:00Z</time></trkpt>
      <trkpt lat="40" lon="11"><time>2026-07-01T12:10:00Z</time></trkpt>
    </trkseg></trk>
    </gpx>""")

    points = geolocate_photos.extract_points(path)
    photo_time = points["Datetime"].min() + timedelta(minutes=5)
    photo = SimpleNamespace(datetime_original=photo_time.strftime("%Y:%m:%d %H:%M:%S"))
    image_path = tmp_path / "photo.jpg"
    image_path.touch()
    write = Mock()
    monkeypatch.setattr(geolocate_photos, "Image", lambda stream: photo)
    monkeypatch.setattr(geolocate_photos, "write_gps", write)

    geolocate_photos.tag_photos(points, [str(image_path)], timedelta(0))

    write.assert_called_once_with(str(image_path), 40.0, 10.5)
