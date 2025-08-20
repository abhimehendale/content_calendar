import pathlib
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .ai import generate_ideas_and_captions, generate_hashtags


PROMPTS_DIR = pathlib.Path(__file__).parent / "prompts"
_env = Environment(
loader=FileSystemLoader(str(PROMPTS_DIR)),
autoescape=select_autoescape(enabled_extensions=(".j2",)),
trim_blocks=True,
lstrip_blocks=True,
)


def _render(name: str, **kwargs) -> str:
    tmpl = _env.get_template(name)
    return tmpl.render(**kwargs)




def make_posts(industry: str, brand_voice: str, target_audience: str, theme: str, count: int = 8):
    template = _render("captions.j2")
    context = {
    "industry": industry,
    "brand_voice": brand_voice,
    "target_audience": target_audience,
    "theme": theme,
    "post_count": count,
    "content_themes": [],
    "keywords": [],
    }
    return generate_ideas_and_captions(template=template, context=context)




def make_hashtags(caption: str, industry: str):
    template = _render("hashtags.j2")
    context = {"caption": caption, "industry": industry}
    return generate_hashtags(template=template, context=context)