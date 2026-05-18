from pages.example_page import ExamplePage


def test_example(page):
    example = ExamplePage(page)
    example.goto()
    assert "Example Domain" in page.title()
