import re
from types import MappingProxyType

from peak_utility.number import RepresentationalInt  # type: ignore

from .racing_code import RacingCode


class RaceGrade(RepresentationalInt):
    """
    A class representing the grade of a race.

    Irish Grade A and B handicaps retain their own labels and identities.
    For ordering, they rank alongside Grade 3 and Listed respectively.

    """

    REGEX = r"G(?:roup|rade|)\s*"
    PHRASES = MappingProxyType({
        RacingCode.FLAT: "group",
        RacingCode.NATIONAL_HUNT: "grade",
    })

    def __new__(cls, grade: str | int | None, racing_code: RacingCode | None = None):
        """
        Create a RaceGrade instance.

        Args:
            grade: The grade to initialize with
            racing_code: The racing code to initialize with

        Raises:
            ValueError: If the grade is not valid

        """
        grade_text = re.sub(RaceGrade.REGEX, "", str(grade or "").title())
        handicap = re.fullmatch(
            r"Grade\s*([AB])(?:\s+Handicap)?", str(grade).strip(), re.IGNORECASE
        )

        if handicap:
            # Use the BHA penalty equivalents as sort ranks, not grade names.
            grade_value = 3 if handicap[1].upper() == "A" else 4
        elif grade_text.isdigit() and 1 <= int(grade_text) < 4:
            grade_value = int(grade_text)
        elif grade_text == "Listed":
            grade_value = 4
        elif int(bool(grade_text)) == 0:
            grade_value = 5
        else:
            raise ValueError(f"{grade} is not a valid RaceGrade")

        code_from_grade = {v: k for k, v in RaceGrade.PHRASES.items()}.get(
            next(
                (x for x in ["grade", "group"] if x in str(grade).lower()),
                "default",
            )
        )

        if code_from_grade and racing_code and code_from_grade != racing_code:
            raise ValueError(
                f"{grade} conflicts with value for racing code: {racing_code.value}"
            )

        instance = super().__new__(cls, grade_value)
        instance._handicap = handicap[1].upper() if handicap else None
        instance.racing_code = code_from_grade or racing_code or RacingCode.FLAT
        return instance

    def __repr__(self):
        if self._handicap:
            return f"<RaceGrade: {self}>"
        return f"<RaceGrade: {str(int(self)) if int(self) < 4 else str(self) or 'Ungraded'}>"

    def __str__(self):
        if self._handicap:
            return f"Grade {self._handicap}"
        if super().__eq__(5):
            return ""
        if super().__eq__(4):
            return "Listed"

        return (
            f"{RaceGrade.PHRASES.get(self.racing_code, 'group').title()} {int(self)!s}"
        )

    def __bool__(self):
        return super().__ne__(5)

    def __hash__(self):
        return hash(str(self))

    def __eq__(self, other):
        if isinstance(other, RaceGrade):
            return self._handicap == other._handicap and super().__eq__(other)
        if (
            not self._handicap
            and isinstance(other, int)
            and other < 4
            and not isinstance(other, RepresentationalInt)
        ):
            return super().__eq__(other)

        return False

    def __ne__(self, other):
        return not self.__eq__(other)

    def __lt__(self, other):
        return super().__gt__(other)

    def __gt__(self, other):
        return super().__lt__(other)
