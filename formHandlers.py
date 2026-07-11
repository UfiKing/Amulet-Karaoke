from flask_wtf import FlaskForm
from wtforms.fields.simple import StringField, SubmitField
from wtforms.fields import SelectField
from wtforms.validators import InputRequired

def linkValidator(link: str):
    

class SongForm(FlaskForm):
    naslov = StringField(
        validators=[InputRequired()],
        render_kw={"placeholder": "Never Gonna Give You Up"}
    )
    izvajalec = StringField(
        validators=[InputRequired()],
        render_kw={"placeholder": "Rick Astley"}
    )
    vzdevek = StringField(
        validators=[InputRequired()],
        render_kw={"placeholder": "Tehnika"},
        name="Ime/Vzdevek"
    )
    vrstaPesmi = SelectField('Pojem(o)', choices=[('Open Call', 'Open Call'), ('Skupinsko', 'Skupinsko'),
                                              ('Solo', 'Solo')])
    link = StringField(
        validators=[InputRequired()],
        render_kw={"placeholder": "https://youtu.be/dQw4w9WgXcQ"},
        name="Povezava do YouTube videa"
    )

    submit = SubmitField("Submit")