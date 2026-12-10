import LandingPage from "./LandingPage";
import { LandingExample, LandingScreenplay } from "./LandingExample";

export default function Page() {
  return <LandingPage
    opening={<LandingScreenplay excerpt />}
    example={<LandingExample />}
    screenplay={<LandingScreenplay />}
  />;
}
