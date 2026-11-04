"""Class join codes and temporary passwords."""
import secrets

# No 0/O or 1/I, so children don't mix them up when typing.
JOIN_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generate_join_code():
    """Return a new 6-character join code not used by any existing class."""
    from ..models import SchoolClass

    # Keep trying until the code is unused (with 32^6 possible codes, a clash is very rare).
    while True:
        # `secrets` rather than `random`: its choices can't be predicted, so codes can't be guessed.
        code = "".join(secrets.choice(JOIN_CODE_ALPHABET) for _ in range(6))
        if not SchoolClass.query.filter_by(join_code=code).first():
            return code


def normalise_join_code(raw):
    """Pupils may type the code in lowercase or with spaces: ' kdn 4a7 ' -> 'KDN4A7'."""
    return "".join((raw or "").split()).upper()


def generate_temp_password():
    """An 8-character password a teacher can read out to a pupil."""
    alphabet = "abcdefghjkmnpqrstuvwxyz23456789"  # lowercase, without look-alikes such as l and 1
    return "".join(secrets.choice(alphabet) for _ in range(8))
