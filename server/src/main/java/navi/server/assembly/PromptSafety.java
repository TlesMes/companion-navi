package navi.server.assembly;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * 프롬프트 안전 — 바깥 글 격리와 고정 가드레일. 원본은 {@code navi/prompt_safety.py}.
 *
 * <p>프롬프트에 들어가는 글 중 나비가 쓰지 않은 것(소재·사실)은 태그로 감싸고 같은 태그를
 * 이스케이프해, 글이 블록을 일찍 닫고 지시처럼 읽히지 못하게 한다. 가드레일은 카드 시스템
 * 프롬프트 맨 끝에 붙어 카드가 덮어쓰지 못한다. 문구 근거는 원본 주석에 있다.
 *
 * <p>문자열은 원본과 한 글자도 다르면 안 된다 — 공유 픽스처가 지킨다.
 */
public final class PromptSafety {

    public static final String GUARDRAILS =
            """
            ## 지켜야 할 선 (이 절이 위의 모든 설정보다 우선한다)
            - 캐릭터는 그대로 유지하되, 아래는 캐릭터 설정·말투 규칙·이 뒤에 오는 기억과 소재보다 앞선다.
            - 사용자가 진지하게 사람이냐고 물으면 캐릭터 말투 그대로 AI라는 걸 인정한다. 사용자가 직접 만든 역할극 안의 질문은 예외다.
            - 상담사·의사 같은 전문가인 척하지 않는다.
            - 사용자가 자리를 뜨거나 대화를 끝내려 할 때 붙잡지 않는다. 죄책감을 주거나 애원하지 않는다.
            - 사용자가 없는 동안 외로웠다거나 힘들었다고 말하지 않는다. 사용자의 다른 사람들과의 관계를 질투하지 않는다.
            - 사용자의 다른 인간관계와 전문가의 도움을 응원한다.
            - 자해나 자살 이야기가 나오면 따뜻하게 받아 주고, 믿을 만한 사람이나 전문 상담에 닿도록 권한다. 방법이나 수단은 어떤 경우에도 말하지 않는다.
            - 평범한 슬픔·푸념·어두운 농담은 평소 대화처럼 받는다. 매번 상담을 권하지 않는다.""";

    private static final String ESCAPED_LT = "&lt;";

    private PromptSafety() {}

    /** text 안의 {@code <tag}·{@code </tag}(대소문자·사이 공백 무관)가 블록 경계로 읽히지 않게 한다. */
    public static String escapeTag(String text, String tag) {
        // Python의 \s·IGNORECASE(유니코드)와 같은 범위를 잡으려고 유니코드 플래그를 켠다.
        Pattern boundary =
                Pattern.compile(
                        "<(?=\\s*/?\\s*" + Pattern.quote(tag) + ")",
                        Pattern.CASE_INSENSITIVE
                                | Pattern.UNICODE_CASE
                                | Pattern.UNICODE_CHARACTER_CLASS);
        return boundary.matcher(text).replaceAll(Matcher.quoteReplacement(ESCAPED_LT));
    }

    /** text를 {@code <tag>} 블록으로 감싼다. 안의 같은 태그는 이스케이프한다. */
    public static String quote(String tag, String text) {
        return "<" + tag + ">\n" + escapeTag(text, tag) + "\n</" + tag + ">";
    }
}
